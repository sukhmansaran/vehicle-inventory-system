"""Main application entry point."""
import os
import sys
from database import init_db, SessionLocal
from sync_manager import SyncManager
from ml_model import PricePredictionModel
from dotenv import load_dotenv

load_dotenv()


def main():
    """Main application function."""
    print("=== Vehicle Inventory Management System ===\n")
    
    # Initialize database
    print("Initializing database...")
    init_db()
    
    # Get target URL
    target_url = os.getenv('TARGET_URL', 'https://www.repentignychevrolet.com/en/used-inventory')
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Perform initial sync
        print(f"\nScraping vehicles from: {target_url}")
        sync_manager = SyncManager(db, target_url)
        sync_log = sync_manager.sync()
        
        print(f"\nSync Results:")
        print(f"  - New vehicles added: {sync_log.vehicles_added}")
        print(f"  - Vehicles removed: {sync_log.vehicles_removed}")
        print(f"  - Vehicles updated: {sync_log.vehicles_updated}")
        print(f"  - Total active vehicles: {sync_log.total_active}")
        
        # Train ML model
        print("\nTraining ML model...")
        ml_model = PricePredictionModel()
        
        if ml_model.train(db):
            print(f"\nML Model Metrics:")
            print(f"  - MAE: ${ml_model.metrics['mae']:.2f}")
            print(f"  - RMSE: ${ml_model.metrics['rmse']:.2f}")
            print(f"  - R² Score: {ml_model.metrics['r2_score']:.4f}")
            
            # Generate predictions
            print("\nGenerating price predictions...")
            ml_model.predict_all(db)
            ml_model.save_model()
            print("Predictions saved to database")
        else:
            print("Not enough data to train ML model")
        
        print("\n=== Setup Complete ===")
        print("\nNext steps:")
        print("1. Start API server: python api.py")
        print("2. Start scheduler: python scheduler.py")
        print("3. Access API at: http://localhost:8000")
        print("4. View API docs at: http://localhost:8000/docs")
        
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()
