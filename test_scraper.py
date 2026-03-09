"""Test script for the scraper."""
import os
from dotenv import load_dotenv
from scraper import VehicleScraper

load_dotenv()


def test_scraper():
    """Test the vehicle scraper."""
    target_url = os.getenv('TARGET_URL', 'https://www.repentignychevrolet.com/en/used-inventory')
    
    print(f"Testing scraper on: {target_url}\n")
    
    scraper = VehicleScraper(target_url)
    vehicles = scraper.scrape_vehicles()
    
    print(f"\n{'='*60}")
    print(f"Total vehicles scraped: {len(vehicles)}")
    print(f"{'='*60}\n")
    
    if vehicles:
        print("Sample vehicle data:")
        for i, vehicle in enumerate(vehicles[:3], 1):
            print(f"\nVehicle {i}:")
            for key, value in vehicle.items():
                if key != 'date_scraped':
                    print(f"  {key}: {value}")
    else:
        print("No vehicles found. Check the scraper logic.")


if __name__ == "__main__":
    test_scraper()
