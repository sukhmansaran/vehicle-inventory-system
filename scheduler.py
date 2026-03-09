"""Automated scheduler for 24-hour sync trigger."""
import os
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger
from database import SessionLocal, init_db
from sync_manager import SyncManager
from ml_model import PricePredictionModel
from dotenv import load_dotenv

load_dotenv()


def scheduled_sync():
    """Execute scheduled sync and ML prediction."""
    print("Starting scheduled sync...")
    
    db = SessionLocal()
    target_url = os.getenv('TARGET_URL', 'https://www.repentignychevrolet.com/en/used-inventory')
    
    try:
        # Perform sync
        sync_manager = SyncManager(db, target_url)
        sync_log = sync_manager.sync()
        
        # Train and predict with ML model
        ml_model = PricePredictionModel()
        ml_model.load_model()
        
        if ml_model.train(db):
            ml_model.predict_all(db)
            ml_model.save_model()
            print("ML predictions updated")
        
        print(f"Scheduled sync completed successfully")
        
    except Exception as e:
        print(f"Scheduled sync failed: {e}")
    finally:
        db.close()


def start_scheduler():
    """Start the APScheduler for automated syncing."""
    init_db()
    
    scheduler = BlockingScheduler()
    interval_hours = int(os.getenv('SCRAPE_INTERVAL_HOURS', 24))
    
    scheduler.add_job(
        scheduled_sync,
        trigger=IntervalTrigger(hours=interval_hours),
        id='vehicle_sync',
        name='Vehicle inventory sync',
        replace_existing=True
    )
    
    print(f"Scheduler started - will run every {interval_hours} hours")
    
    # Run immediately on startup
    scheduled_sync()
    
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("Scheduler stopped")


if __name__ == "__main__":
    start_scheduler()
