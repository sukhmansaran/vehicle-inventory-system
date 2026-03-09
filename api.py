"""FastAPI application for vehicle inventory."""
import os
from datetime import datetime
from typing import List, Optional
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db, Vehicle, SyncLog, init_db
from sync_manager import SyncManager
from ml_model import PricePredictionModel
from dotenv import load_dotenv

load_dotenv()

# Global ML model
ml_model = PricePredictionModel()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database and load ML model on startup."""
    init_db()
    ml_model.load_model()
    print("API started successfully")
    yield
    # Cleanup on shutdown (if needed)
    print("API shutting down")


app = FastAPI(title="Vehicle Inventory API", version="1.0.0", lifespan=lifespan)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Response models
class VehicleResponse(BaseModel):
    id: int
    vin: str
    title: Optional[str]
    price: Optional[float]
    year: Optional[int]
    mileage: Optional[float]
    fuel_type: Optional[str]
    transmission: Optional[str]
    model: Optional[str]
    predicted_price: Optional[float]
    status: str
    
    class Config:
        from_attributes = True


class SyncStatusResponse(BaseModel):
    last_sync: Optional[str]
    vehicles_added: int
    vehicles_removed: int
    vehicles_updated: int
    total_active: int
    status: str


class MLMetricsResponse(BaseModel):
    mae: Optional[float]
    rmse: Optional[float]
    r2_score: Optional[float]
    model_trained: bool


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Vehicle Inventory API",
        "version": "1.0.0",
        "endpoints": [
            "/vehicles",
            "/vehicles/{id}/predict",
            "/sync-status",
            "/trigger-sync",
            "/ml-metrics"
        ]
    }


@app.get("/vehicles", response_model=List[VehicleResponse])
async def get_vehicles(
    status: str = "active",
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all vehicles from database."""
    vehicles = db.query(Vehicle).filter(
        Vehicle.status == status
    ).offset(skip).limit(limit).all()
    
    return vehicles


@app.get("/vehicles/{vehicle_id}", response_model=VehicleResponse)
async def get_vehicle(vehicle_id: int, db: Session = Depends(get_db)):
    """Get a specific vehicle by ID."""
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    
    return vehicle


@app.get("/vehicles/{vehicle_id}/predict")
async def predict_vehicle_price(vehicle_id: int, db: Session = Depends(get_db)):
    """Get predicted price for a specific vehicle."""
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    
    if not ml_model.model:
        raise HTTPException(status_code=503, detail="ML model not trained")
    
    vehicle_data = {
        'year': vehicle.year or 2020,
        'mileage': vehicle.mileage or 50000,
        'fuel_type': vehicle.fuel_type or 'Unknown',
        'transmission': vehicle.transmission or 'Unknown',
        'model': vehicle.model or 'Unknown'
    }
    
    predicted_price = ml_model.predict(vehicle_data)
    
    return {
        "vehicle_id": vehicle.id,
        "vin": vehicle.vin,
        "actual_price": vehicle.price,
        "predicted_price": predicted_price,
        "difference": vehicle.price - predicted_price if vehicle.price else None
    }


@app.get("/sync-status", response_model=SyncStatusResponse)
async def get_sync_status(db: Session = Depends(get_db)):
    """Get the last sync status."""
    last_sync = db.query(SyncLog).order_by(SyncLog.sync_time.desc()).first()
    
    if not last_sync:
        return {
            "last_sync": None,
            "vehicles_added": 0,
            "vehicles_removed": 0,
            "vehicles_updated": 0,
            "total_active": 0,
            "status": "never_synced"
        }
    
    return {
        "last_sync": last_sync.sync_time.isoformat(),
        "vehicles_added": last_sync.vehicles_added,
        "vehicles_removed": last_sync.vehicles_removed,
        "vehicles_updated": last_sync.vehicles_updated,
        "total_active": last_sync.total_active,
        "status": last_sync.status
    }


@app.post("/trigger-sync")
async def trigger_sync(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Manually trigger a scrape and sync cycle."""
    target_url = os.getenv('TARGET_URL', 'https://www.repentignychevrolet.com/en/used-inventory')
    
    def sync_task():
        db_session = next(get_db())
        try:
            sync_manager = SyncManager(db_session, target_url)
            sync_log = sync_manager.sync()
            
            # Retrain ML model
            if ml_model.train(db_session):
                ml_model.predict_all(db_session)
                ml_model.save_model()
        finally:
            db_session.close()
    
    background_tasks.add_task(sync_task)
    
    return {
        "message": "Sync triggered successfully",
        "status": "processing"
    }


@app.get("/ml-metrics", response_model=MLMetricsResponse)
async def get_ml_metrics():
    """Get ML model performance metrics."""
    if not ml_model.model:
        return {
            "mae": None,
            "rmse": None,
            "r2_score": None,
            "model_trained": False
        }
    
    return {
        "mae": ml_model.metrics.get('mae'),
        "rmse": ml_model.metrics.get('rmse'),
        "r2_score": ml_model.metrics.get('r2_score'),
        "model_trained": True
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
