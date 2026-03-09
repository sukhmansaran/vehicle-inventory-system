"""Database synchronization manager."""
from datetime import datetime
from sqlalchemy.orm import Session
from database import Vehicle, SyncLog
from scraper import VehicleScraper


class SyncManager:
    """Manages synchronization between scraped data and database."""
    
    def __init__(self, db: Session, target_url: str):
        self.db = db
        self.target_url = target_url
        self.scraper = VehicleScraper(target_url)
    
    def sync(self):
        """Perform full sync operation."""
        sync_log = SyncLog(
            sync_time=datetime.utcnow(),
            vehicles_added=0,
            vehicles_removed=0,
            vehicles_updated=0,
            total_active=0
        )
        
        try:
            # Scrape current inventory
            print("Starting scrape...")
            scraped_vehicles = self.scraper.scrape_vehicles()
            scraped_vins = {v['vin'] for v in scraped_vehicles}
            
            # Get existing vehicles from database
            existing_vehicles = self.db.query(Vehicle).filter(Vehicle.status == 'active').all()
            existing_vins = {v.vin for v in existing_vehicles}
            
            # Add new vehicles
            new_vins = scraped_vins - existing_vins
            
            for vehicle_data in scraped_vehicles:
                if vehicle_data['vin'] in new_vins:
                    # Check if VIN already exists (safety check)
                    existing = self.db.query(Vehicle).filter(Vehicle.vin == vehicle_data['vin']).first()
                    if not existing:
                        try:
                            vehicle = Vehicle(**vehicle_data)
                            self.db.add(vehicle)
                            sync_log.vehicles_added += 1
                        except Exception as e:
                            print(f"  ERROR adding vehicle {vehicle_data['vin']}: {e}")
                            raise
            
            # Update existing vehicles
            for vehicle_data in scraped_vehicles:
                if vehicle_data['vin'] in existing_vins:
                    vehicle = self.db.query(Vehicle).filter(
                        Vehicle.vin == vehicle_data['vin']
                    ).first()
                    
                    if vehicle:
                        updated = False
                        for key, value in vehicle_data.items():
                            if key not in ['date_scraped', 'vin'] and getattr(vehicle, key) != value:
                                setattr(vehicle, key, value)
                                updated = True
                        
                        if updated:
                            vehicle.last_seen = datetime.utcnow()
                            sync_log.vehicles_updated += 1
                        else:
                            vehicle.last_seen = datetime.utcnow()
            
            # Mark removed vehicles as inactive
            removed_vins = existing_vins - scraped_vins
            for vin in removed_vins:
                vehicle = self.db.query(Vehicle).filter(Vehicle.vin == vin).first()
                if vehicle:
                    vehicle.status = 'inactive'
                    sync_log.vehicles_removed += 1
            
            # Count total active vehicles
            sync_log.total_active = self.db.query(Vehicle).filter(
                Vehicle.status == 'active'
            ).count()
            
            sync_log.status = 'success'
            self.db.add(sync_log)
            self.db.commit()
            
            print(f"Sync completed: +{sync_log.vehicles_added} -{sync_log.vehicles_removed} ~{sync_log.vehicles_updated}")
            return sync_log
            
        except Exception as e:
            self.db.rollback()  # Rollback on error
            sync_log.status = 'failed'
            sync_log.error_message = str(e)
            self.db.add(sync_log)
            self.db.commit()
            print(f"Sync failed: {e}")
            raise
