# System Architecture

## Overview

The Vehicle Inventory Management System is a complete end-to-end solution for automated vehicle data collection, synchronization, and price prediction using machine learning. The system follows a modular architecture with clear separation of concerns.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          External Website                                │
│      https://www.repentignychevrolet.com/en/used-inventory              │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 │ HTTP/Selenium WebDriver
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        Web Scraper Module                                │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  • Selenium WebDriver (Chrome headless)                           │  │
│  │  • BeautifulSoup4 HTML Parser                                     │  │
│  │  • Dynamic content handling (JavaScript rendering)                │  │
│  │  • Automatic "Load More" button clicking                          │  │
│  │  • Pagination support                                             │  │
│  │  • Error handling & retry logic                                   │  │
│  │  • SSL certificate error handling                                 │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 │ Extracted Vehicle Data (JSON)
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      Sync Manager Module                                 │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  • Compare scraped data with database                             │  │
│  │  • Identify new vehicles (VIN-based)                              │  │
│  │  • Detect removed vehicles                                        │  │
│  │  • Track updated records (price changes, etc.)                    │  │
│  │  • Mark inactive vehicles                                         │  │
│  │  • Generate sync logs with statistics                             │  │
│  │  • Transaction management & rollback                              │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 │ CRUD Operations
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        Database Layer (SQLite)                           │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Tables:                                                          │  │
│  │  ┌─────────────────────────────────────────────────────────────┐ │  │
│  │  │ vehicles                                                      │ │  │
│  │  │  - id (PK, auto-increment)                                   │ │  │
│  │  │  - vin (unique, indexed)                                     │ │  │
│  │  │  - title, price, year, mileage                               │ │  │
│  │  │  - fuel_type, transmission, model, trim                      │ │  │
│  │  │  - listing_url, website_url                                  │ │  │
│  │  │  - predicted_price                                           │ │  │
│  │  │  - date_scraped, last_seen                                   │ │  │
│  │  │  - status (active/inactive)                                  │ │  │
│  │  └─────────────────────────────────────────────────────────────┘ │  │
│  │  ┌─────────────────────────────────────────────────────────────┐ │  │
│  │  │ sync_logs                                                     │ │  │
│  │  │  - id (PK, auto-increment)                                   │ │  │
│  │  │  - sync_time                                                 │ │  │
│  │  │  - vehicles_added, vehicles_removed, vehicles_updated        │ │  │
│  │  │  - total_active                                              │ │  │
│  │  │  - status, error_message                                     │ │  │
│  │  └─────────────────────────────────────────────────────────────┘ │  │
│  │                                                                   │  │
│  │  ORM: SQLAlchemy                                                 │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 │ Vehicle Records
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    ML Price Prediction Module                            │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Feature Engineering:                                             │  │
│  │  • Year (numeric)                                                 │  │
│  │  • Mileage (numeric, normalized)                                  │  │
│  │  • Model (categorical → one-hot encoding)                         │  │
│  │  • Fuel Type (categorical → one-hot encoding)                     │  │
│  │  • Transmission (categorical → one-hot encoding)                  │  │
│  │                                                                   │  │
│  │  Model: XGBoost Regressor                                         │  │
│  │  • Training: 80/20 train-test split                              │  │
│  │  • Evaluation: MAE, RMSE, R² Score                               │  │
│  │  • Persistence: model.pkl (pickle format)                         │  │
│  │  • Auto-retraining: After each sync cycle                        │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 │ Predictions
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         REST API Layer (FastAPI)                         │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  Endpoints:                                                       │  │
│  │  • GET  /                    - API info                           │  │
│  │  • GET  /vehicles            - List all vehicles (paginated)      │  │
│  │  • GET  /vehicles/{id}       - Get vehicle details                │  │
│  │  • GET  /vehicles/{id}/predict - Get price prediction             │  │
│  │  • GET  /sync-status         - Last sync information              │  │
│  │  • POST /trigger-sync        - Manual sync trigger                │  │
│  │  • GET  /ml-metrics          - Model performance metrics          │  │
│  │                                                                   │  │
│  │  Features:                                                        │  │
│  │  • CORS enabled                                                   │  │
│  │  • Auto-generated OpenAPI docs (/docs)                           │  │
│  │  • Background task processing                                     │  │
│  │  • Lifespan context management                                    │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │
                                 │ HTTP/JSON
                                 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      Client Applications                                 │
│  ┌──────────────────────────┐  ┌──────────────────────────────────────┐ │
│  │  Streamlit Dashboard     │  │  External Clients                    │ │
│  │  • Vehicle inventory     │  │  • Postman                           │ │
│  │  • Price visualizations  │  │  • Frontend apps                     │ │
│  │  • ML metrics display    │  │  • Mobile apps                       │ │
│  │  • Sync statistics       │  │  • Third-party integrations          │ │
│  └──────────────────────────┘  └──────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                      Automation & Scheduling                             │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  APScheduler (Primary)                                            │  │
│  │  • IntervalTrigger: Every 24 hours                                │  │
│  │  • Executes: Scrape → Sync → ML Training → Predictions           │  │
│  │  • Persistent: Runs as background service                         │  │
│  │                                                                   │  │
│  │  n8n Workflow (Alternative)                                       │  │
│  │  • Visual workflow automation                                     │  │
│  │  • Schedule trigger: 24-hour interval                             │  │
│  │  • HTTP requests to API endpoints                                 │  │
│  └───────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. Initial Scraping Flow
```
User runs app.py
    ↓
Initialize Database (create tables)
    ↓
VehicleScraper.scrape_vehicles()
    ↓
Load webpage with Selenium
    ↓
Scroll and click "Load More" buttons
    ↓
Parse HTML with BeautifulSoup
    ↓
Extract vehicle data (VIN, price, year, etc.)
    ↓
Return list of vehicle dictionaries
    ↓
SyncManager.sync()
    ↓
Compare with database (VIN-based)
    ↓
Add new vehicles to database
    ↓
Commit transaction
    ↓
PricePredictionModel.train()
    ↓
Load vehicle data from database
    ↓
Feature engineering & encoding
    ↓
Train XGBoost model
    ↓
Calculate metrics (MAE, RMSE, R²)
    ↓
Save model to disk (model.pkl)
    ↓
Generate predictions for all vehicles
    ↓
Update database with predicted prices
```

### 2. Automated Sync Flow (Every 24 Hours)
```
APScheduler triggers sync_job()
    ↓
VehicleScraper.scrape_vehicles()
    ↓
Extract current website inventory
    ↓
SyncManager.sync()
    ↓
Compare scraped VINs with database VINs
    ↓
Identify changes:
    • New VINs → Add to database
    • Missing VINs → Mark as inactive
    • Existing VINs → Update if changed
    ↓
Create SyncLog entry
    ↓
Commit all changes
    ↓
PricePredictionModel.train()
    ↓
Retrain model with updated data
    ↓
Generate new predictions
    ↓
Update database with predictions
    ↓
Log completion
```

### 3. API Request Flow
```
Client sends HTTP request
    ↓
FastAPI receives request
    ↓
Route handler processes request
    ↓
Database query via SQLAlchemy
    ↓
Data transformation (ORM → Pydantic)
    ↓
JSON response returned
    ↓
Client receives data
```

## Component Details

### Web Scraper Module (`scraper.py`)

**Responsibilities:**
- Initialize Selenium WebDriver with Chrome
- Navigate to target URL
- Handle dynamic content loading
- Click "Load More" buttons automatically
- Parse HTML structure
- Extract vehicle attributes
- Handle errors and retries

**Key Classes:**
- `VehicleScraper`: Main scraper class

**Key Methods:**
- `setup_driver()`: Configure Chrome WebDriver
- `scrape_vehicles()`: Main scraping logic
- `extract_vehicle_data()`: Parse individual vehicle cards
- `extract_number()`: Extract numeric values from text

**Technologies:**
- Selenium WebDriver
- BeautifulSoup4
- ChromeDriver Manager
- Regular expressions

### Sync Manager Module (`sync_manager.py`)

**Responsibilities:**
- Coordinate scraping and database operations
- Implement sync logic (add/update/remove)
- Track changes and generate logs
- Handle database transactions
- Error handling and rollback

**Key Classes:**
- `SyncManager`: Orchestrates synchronization

**Key Methods:**
- `sync()`: Main synchronization logic
- Comparison algorithms for VIN matching
- Transaction management

**Sync Logic:**
```python
scraped_vins = {vehicle['vin'] for vehicle in scraped_data}
existing_vins = {vehicle.vin for vehicle in db_vehicles}

new_vins = scraped_vins - existing_vins        # Add these
removed_vins = existing_vins - scraped_vins    # Mark inactive
existing_vins = scraped_vins & existing_vins   # Check for updates
```

### Database Layer (`database.py`)

**Responsibilities:**
- Define data models
- Manage database connections
- Provide session management
- Initialize database schema

**Key Classes:**
- `Vehicle`: Vehicle inventory model
- `SyncLog`: Synchronization log model
- `Base`: SQLAlchemy declarative base

**Key Functions:**
- `init_db()`: Create all tables
- `get_db()`: Session factory generator

**Technologies:**
- SQLAlchemy ORM
- SQLite database

### ML Module (`ml_model.py`)

**Responsibilities:**
- Feature engineering and preprocessing
- Model training and evaluation
- Price prediction generation
- Model persistence
- Metrics calculation

**Key Classes:**
- `PricePredictionModel`: ML pipeline manager

**Key Methods:**
- `train()`: Train model on database data
- `predict()`: Generate single prediction
- `predict_all()`: Batch predictions
- `save_model()`: Persist model to disk
- `load_model()`: Load saved model

**Feature Engineering:**
```python
Features:
- year: Numeric (as-is)
- mileage: Numeric (normalized)
- model: Categorical (one-hot encoded)
- fuel_type: Categorical (one-hot encoded)
- transmission: Categorical (one-hot encoded)

Target:
- price: Numeric (continuous)
```

**Model Pipeline:**
1. Data cleaning (remove nulls, outliers)
2. Feature encoding (one-hot for categoricals)
3. Train-test split (80/20)
4. XGBoost training
5. Evaluation (MAE, RMSE, R²)
6. Model serialization

### API Layer (`api.py`)

**Responsibilities:**
- Expose REST endpoints
- Handle HTTP requests/responses
- Validate input data
- Manage background tasks
- Serve API documentation

**Key Components:**
- FastAPI application instance
- Pydantic response models
- Route handlers
- Lifespan context manager
- CORS middleware

**Response Models:**
- `VehicleResponse`: Vehicle data structure
- `SyncStatusResponse`: Sync information
- `MLMetricsResponse`: Model metrics

### Scheduler Module (`scheduler.py`)

**Responsibilities:**
- Schedule periodic tasks
- Execute sync jobs
- Maintain persistent scheduling
- Handle job failures

**Key Components:**
- APScheduler BackgroundScheduler
- IntervalTrigger (24 hours)
- Job execution logic

**Scheduling Configuration:**
```python
scheduler.add_job(
    func=sync_job,
    trigger=IntervalTrigger(hours=24),
    id='vehicle_sync',
    name='Vehicle Inventory Sync',
    replace_existing=True
)
```

### Dashboard Module (`dashboard.py`)

**Responsibilities:**
- Visualize vehicle inventory
- Display ML metrics
- Show sync statistics
- Interactive data exploration

**Key Features:**
- Real-time data loading
- Interactive charts (Plotly)
- Filtering and search
- Responsive layout

## Design Patterns

### 1. Repository Pattern
Database access is abstracted through SQLAlchemy ORM, providing a clean interface for data operations.

### 2. Service Layer Pattern
Business logic is separated into dedicated modules (SyncManager, PricePredictionModel).

### 3. Dependency Injection
FastAPI's dependency injection system manages database sessions.

### 4. Factory Pattern
Session factory for database connections (`SessionLocal`).

### 5. Singleton Pattern
ML model instance is shared across API requests.

## Security Considerations

1. **Environment Variables**: Sensitive configuration in `.env` file
2. **SQL Injection Prevention**: SQLAlchemy ORM parameterized queries
3. **CORS Configuration**: Controlled cross-origin access
4. **Error Handling**: No sensitive data in error messages
5. **Input Validation**: Pydantic models validate API inputs

## Scalability Considerations

### Current Architecture (Single Instance)
- SQLite database (file-based)
- In-memory ML model
- Single-threaded scraping
- Local file storage

### Scaling Options

**Horizontal Scaling:**
- Replace SQLite with PostgreSQL/MySQL
- Implement Redis for caching
- Use message queue (RabbitMQ/Celery) for async tasks
- Deploy multiple API instances behind load balancer

**Vertical Scaling:**
- Increase server resources
- Optimize database queries
- Implement connection pooling
- Use async scraping (multiple browsers)

**Cloud Deployment:**
- Containerize with Docker
- Deploy to Kubernetes
- Use managed database (AWS RDS, Google Cloud SQL)
- Implement auto-scaling

## Performance Optimization

1. **Database Indexing**: VIN field indexed for fast lookups
2. **Batch Operations**: Bulk inserts and updates
3. **Connection Pooling**: SQLAlchemy session management
4. **Caching**: ML model loaded once and reused
5. **Lazy Loading**: Pagination for large datasets

## Monitoring & Logging

**Logging Levels:**
- INFO: Normal operations (scraping, sync, predictions)
- WARNING: Recoverable errors (missing fields)
- ERROR: Critical failures (database errors, scraping failures)

**Metrics Tracked:**
- Sync statistics (added/removed/updated counts)
- ML model performance (MAE, RMSE, R²)
- API response times
- Scraping duration

## Error Handling Strategy

1. **Graceful Degradation**: Continue operation with partial data
2. **Retry Logic**: Automatic retries for transient failures
3. **Transaction Rollback**: Database consistency on errors
4. **Comprehensive Logging**: Detailed error messages for debugging
5. **User Feedback**: Clear error messages in API responses

## Future Enhancements

1. **Historical Price Tracking**: Track price changes over time
2. **Advanced Analytics**: Trend analysis, market insights
3. **Multi-Dealership Support**: Scrape multiple websites
4. **Real-time Notifications**: Alert on price drops
5. **Advanced ML Models**: Deep learning, ensemble methods
6. **User Authentication**: Secure API access
7. **Rate Limiting**: Prevent API abuse
8. **Webhook Support**: Push notifications for changes
9. **GraphQL API**: Alternative to REST
10. **Mobile App**: Native iOS/Android applications

## Technology Choices Rationale

**Selenium over Requests:**
- Handles JavaScript-rendered content
- Supports dynamic page interactions
- Can click buttons and scroll

**SQLite over PostgreSQL:**
- Simpler setup for development
- No separate database server required
- Easy to migrate to PostgreSQL later

**XGBoost over Linear Regression:**
- Better handles non-linear relationships
- More accurate predictions
- Robust to outliers

**FastAPI over Flask:**
- Automatic API documentation
- Built-in data validation
- Async support
- Modern Python features

**APScheduler over Cron:**
- Cross-platform compatibility
- Python-native solution
- Easier to configure and manage

## Conclusion

This architecture provides a robust, maintainable, and scalable solution for vehicle inventory management with automated data collection, intelligent synchronization, and machine learning-powered price predictions. The modular design allows for easy extension and modification of individual components without affecting the entire system.
