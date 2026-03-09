"""Database models and connection management."""
import os
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

Base = declarative_base()


class Vehicle(Base):
    """Vehicle inventory model."""
    __tablename__ = 'vehicles'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    vin = Column(String, unique=True, nullable=False, index=True)
    title = Column(String)
    price = Column(Float)
    year = Column(Integer)
    mileage = Column(Float)
    fuel_type = Column(String)
    transmission = Column(String)
    model = Column(String)
    trim = Column(String)
    listing_url = Column(String)
    website_url = Column(String)
    predicted_price = Column(Float)
    date_scraped = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default='active')
    
    def to_dict(self):
        """Convert model to dictionary."""
        return {
            'id': self.id,
            'vin': self.vin,
            'title': self.title,
            'price': self.price,
            'year': self.year,
            'mileage': self.mileage,
            'fuel_type': self.fuel_type,
            'transmission': self.transmission,
            'model': self.model,
            'trim': self.trim,
            'listing_url': self.listing_url,
            'website_url': self.website_url,
            'predicted_price': self.predicted_price,
            'date_scraped': self.date_scraped.isoformat() if self.date_scraped else None,
            'last_seen': self.last_seen.isoformat() if self.last_seen else None,
            'status': self.status
        }


class SyncLog(Base):
    """Sync operation log model."""
    __tablename__ = 'sync_logs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    sync_time = Column(DateTime, default=datetime.utcnow)
    vehicles_added = Column(Integer, default=0)
    vehicles_removed = Column(Integer, default=0)
    vehicles_updated = Column(Integer, default=0)
    total_active = Column(Integer, default=0)
    status = Column(String)
    error_message = Column(String, nullable=True)


# Database connection
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///vehicle_inventory.db')
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def init_db():
    """Initialize database tables."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
