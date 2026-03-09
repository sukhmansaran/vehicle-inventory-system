"""Web scraping module for vehicle inventory."""
import time
import re
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup


class VehicleScraper:
    """Scraper for vehicle inventory data."""
    
    def __init__(self, url):
        self.url = url
        self.driver = None
        
    def setup_driver(self):
        """Setup Selenium WebDriver."""
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--ignore-certificate-errors')
        chrome_options.add_argument('--ignore-ssl-errors')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        
    def close_driver(self):
        """Close WebDriver."""
        if self.driver:
            self.driver.quit()

    def extract_number(self, text):
        """Extract numeric value from text."""
        if not text:
            return None
        match = re.search(r'[\d,]+', text.replace(' ', ''))
        if match:
            return float(match.group().replace(',', ''))
        return None
    
    def scrape_vehicles(self):
        """Scrape vehicle data from the website."""
        vehicles = []
        
        try:
            self.setup_driver()
            print(f"Loading URL: {self.url}")
            self.driver.get(self.url)
            
            # Wait for page to load
            time.sleep(5)
            
            # Scroll down to make sure all initial content and the Load More button are visible
            print("Scrolling to load initial content...")
            for _ in range(3):
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
            
            # Click "Load More" button repeatedly to load all vehicles
            max_clicks = 20  # Safety limit
            clicks = 0
            consecutive_failures = 0
            
            while clicks < max_clicks and consecutive_failures < 3:
                try:
                    # Scroll to bottom to ensure button is visible
                    self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(1)
                    
                    # Look for "Load More" button with the correct selector
                    load_more_selectors = [
                        (By.CLASS_NAME, "listing-used-button-loading"),
                        (By.XPATH, "//button[contains(@class, 'listing-used-button-loading')]"),
                        (By.XPATH, "//button[contains(text(), 'LOAD MORE')]"),
                    ]
                    
                    button_found = False
                    for by_method, selector in load_more_selectors:
                        try:
                            load_more_button = WebDriverWait(self.driver, 3).until(
                                EC.presence_of_element_located((by_method, selector))
                            )
                            
                            if load_more_button.is_displayed() and load_more_button.is_enabled():
                                # Scroll to button
                                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", load_more_button)
                                time.sleep(1)
                                # Click button
                                load_more_button.click()
                                print(f"Clicked 'Load More' button (click {clicks + 1})")
                                time.sleep(4)  # Wait for new content to load
                                clicks += 1
                                consecutive_failures = 0  # Reset failure counter
                                button_found = True
                                break
                        except:
                            continue
                    
                    if not button_found:
                        consecutive_failures += 1
                        if consecutive_failures >= 3:
                            print("No more 'Load More' button found after 3 attempts")
                            break
                        time.sleep(2)  # Wait a bit before retrying
                        
                except Exception as e:
                    consecutive_failures += 1
                    if consecutive_failures >= 3:
                        print(f"No more vehicles to load")
                        break
                    time.sleep(2)
            
            # Final scroll to ensure all content is loaded
            last_height = self.driver.execute_script("return document.body.scrollHeight")
            for _ in range(3):
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                new_height = self.driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    break
                last_height = new_height
            
            # Parse page content
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # Find vehicle cards using the correct selector
            vehicle_cards = soup.find_all('div', class_='listing-tile')
            
            if not vehicle_cards:
                # Fallback to generic search
                vehicle_cards = soup.find_all('div', class_=re.compile(r'vehicle|inventory|card', re.I))
            
            print(f"Found {len(vehicle_cards)} potential vehicle cards")
            
            for card in vehicle_cards:
                try:
                    vehicle_data = self.extract_vehicle_data(card)
                    if vehicle_data and vehicle_data.get('vin'):
                        vehicles.append(vehicle_data)
                except Exception as e:
                    print(f"Error extracting vehicle: {e}")
                    continue
            
            print(f"Successfully extracted {len(vehicles)} vehicles")
            
        except Exception as e:
            print(f"Scraping error: {e}")
        finally:
            self.close_driver()
        
        return vehicles
    
    def extract_vehicle_data(self, card):
        """Extract data from a vehicle card."""
        data = {
            'website_url': self.url,
            'date_scraped': datetime.utcnow()
        }
        
        # Get all text from card for debugging
        card_text = card.get_text(strip=True)
        
        # Extract VIN (priority)
        vin_match = re.search(r'[A-HJ-NPR-Z0-9]{17}', card_text)
        if vin_match:
            data['vin'] = vin_match.group()
        else:
            return None  # Skip if no VIN found
        
        # Extract title and year from car-name
        car_name = card.find('div', class_='car-name')
        if car_name:
            title_text = car_name.get_text(strip=True)
            data['title'] = title_text
            
            # Extract year from title
            year_match = re.search(r'\b(19|20)\d{2}\b', title_text)
            if year_match:
                data['year'] = int(year_match.group())
            
            # Extract model
            model_patterns = r'\b(Silverado|Equinox|Traverse|Malibu|Cruze|Trax|Blazer|Tahoe|Suburban|Colorado|Camaro|Corvette|Trailblazer|Bolt|Spark)\b'
            model_match = re.search(model_patterns, title_text, re.I)
            if model_match:
                data['model'] = model_match.group(1)
        
        # Extract trim from car-meta
        trim_elem = card.find('div', class_='car-meta')
        if trim_elem:
            # Get the last car-meta which usually contains trim
            all_metas = card.find_all('div', class_='car-meta')
            for meta in all_metas:
                meta_text = meta.get_text(strip=True)
                # Skip if it's stock number or VIN
                if not meta_text.startswith('#') and 'VIN' not in meta_text and len(meta_text) < 20:
                    data['trim'] = meta_text
        
        # Extract transmission
        trans_elem = card.find('div', class_='listing-tile-transmission')
        if trans_elem:
            trans_p = trans_elem.find('p')
            if trans_p:
                data['transmission'] = trans_p.get_text(strip=True)
        
        # Extract drivetrain (store as fuel_type for now, or we can add a new field)
        drive_elem = card.find('div', class_='listing-tile-drivetrain')
        if drive_elem:
            drive_p = drive_elem.find('p')
            if drive_p:
                drivetrain = drive_p.get_text(strip=True)
                # Check if it mentions fuel type
                if any(fuel in card_text.lower() for fuel in ['electric', 'hybrid', 'diesel', 'gas']):
                    fuel_patterns = r'\b(gas|gasoline|diesel|electric|hybrid|essence|électrique)\b'
                    fuel_match = re.search(fuel_patterns, card_text, re.I)
                    if fuel_match:
                        data['fuel_type'] = fuel_match.group(1).capitalize()
                else:
                    # Default based on model
                    if 'Bolt' in data.get('model', ''):
                        data['fuel_type'] = 'Electric'
                    else:
                        data['fuel_type'] = 'Gasoline'
        
        # Extract mileage
        km_elem = card.find('div', class_='listing-tile-km')
        if km_elem:
            km_p = km_elem.find('p')
            if km_p:
                km_text = km_p.get_text(strip=True)
                data['mileage'] = self.extract_number(km_text)
        
        # Extract price
        price_elem = card.find('div', class_='price')
        if price_elem:
            price_text = price_elem.get_text(strip=True)
            data['price'] = self.extract_number(price_text)
        
        # Extract listing URL
        link_elem = card.find('a', href=True)
        if link_elem:
            href = link_elem['href']
            if href.startswith('/'):
                base_url = '/'.join(self.url.split('/')[:3])
                data['listing_url'] = base_url + href
            elif not href.startswith('http'):
                data['listing_url'] = self.url
            else:
                data['listing_url'] = href
        else:
            data['listing_url'] = self.url
        
        return data
