# Vehicle Inventory Management System

## Overview

An end-to-end automated solution for vehicle inventory management that scrapes vehicle data from dealership websites, stores it in a database with automated synchronization, and applies machine learning to predict vehicle prices. The system demonstrates complete automation capabilities including scheduled scraping, intelligent data sync, and predictive analytics.

## Features

### 1. Web Scraping & Data Extraction
- Automated scraper using Selenium WebDriver with Chrome
- Extracts comprehensive vehicle data including:
  - Title/Name
  - VIN (Vehicle Identification Number)
  - Price
  - Mileage
  - Year
  - Fuel Type
  - Transmission
  - Model
  - Trim Level
  - Listing URL
  - Website URL
- Handles dynamic content and pagination
- Automatic "Load More" button clicking
- Robust error handling and retry logic

### 2. Database Storage
- SQLite database with structured schema
- Comprehensive vehicle attributes storage
- Metadata tracking:
  - `date_scraped`: When the vehicle was first discovered
  - `last_seen`: Last time the vehicle was found on the website
  - `status`: active/inactive status
- Automatic table creation and initialization

### 3. Automated 24-Hour Sync Trigger
- Scheduled automation using APScheduler
- Runs every 24 hours to synchronize database with live website
- Intelligent sync logic:
  - **Add new vehicles**: Detects and adds vehicles not in database
  - **Remove delisted vehicles**: Marks vehicles as inactive when no longer on website
  - **Update existing records**: Updates changed vehicle details (e.g., price changes)
- Comprehensive sync logging with statistics

### 4. ML-Based Price Prediction
- XGBoost regression model for price prediction
- Features used:
  - Year
  - Mileage
  - Model
  - Fuel Type
  - Transmission
- Performance metrics reported:
  - MAE (Mean Absolute Error)
  - RMSE (Root Mean Square Error)
  - R² Score
- Automatic model retraining after each sync cycle
- Predictions saved to database for all vehicles

### 5. REST API
- FastAPI-based RESTful API
- Endpoints:
  - `GET /` - API information and available endpoints
  - `GET /vehicles` - Return all active vehicles (with pagination)
  - `GET /vehicles/{id}` - Get specific vehicle details
  - `GET /vehicles/{id}/predict` - Return predicted price for a vehicle
  - `GET /sync-status` - Last sync timestamp and summary
  - `POST /trigger-sync` - Manually trigger scrape + sync cycle
  - `GET /ml-metrics` - ML model performance metrics
- Interactive API documentation at `/docs`
- CORS enabled for frontend integration

### 6. Analytics Dashboard
- Streamlit-based interactive dashboard
- Real-time visualizations:
  - Price distribution histograms
  - Actual vs Predicted price comparison
  - Model performance metrics
  - Sync statistics
  - Vehicle inventory overview
- Filter and search capabilities

## Technology Stack

- **Web Scraping**: Selenium, BeautifulSoup4, ChromeDriver
- **Database**: SQLite with SQLAlchemy ORM
- **Machine Learning**: XGBoost, scikit-learn, pandas, numpy
- **API**: FastAPI, Uvicorn
- **Scheduling**: APScheduler
- **Dashboard**: Streamlit, Plotly
- **Containerization**: Docker, Docker Compose
- **Automation**: n8n workflow (optional)

## Project Structure

```
.
├── app.py                  # Main application entry point
├── scraper.py             # Web scraping module
├── database.py            # Database models and connection
├── sync_manager.py        # Synchronization logic
├── ml_model.py            # ML model training and prediction
├── api.py                 # FastAPI REST API
├── scheduler.py           # Automated scheduling
├── dashboard.py           # Streamlit analytics dashboard
├── requirements.txt       # Python dependencies
├── docker-compose.yml     # Docker orchestration
├── Dockerfile            # Container configuration
├── n8n_workflow.json     # n8n automation workflow
├── .env                  # Environment variables
├── README.md             # This file
├── QUICKSTART.md         # Quick start guide
├── ARCHITECTURE.md       # System architecture
└── DEPLOYMENT.md         # Deployment instructions
```

## Installation & Setup

### Prerequisites
- Python 3.8+
- Chrome browser (for Selenium)
- Git

### Quick Start

#### Windows
```bash
.\setup.bat
```

#### Linux/Mac
```bash
chmod +x setup.sh
./setup.sh
```

### Manual Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd vehicle-inventory-system
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate  # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Initialize database and run first scrape:
```bash
python app.py
```

## Usage

### Running the Application

1. **Initial Setup** (scrape and populate database):
```bash
python app.py
```

2. **Start API Server**:
```bash
python api.py
```
Access API at: http://localhost:8000
API Documentation: http://localhost:8000/docs

3. **Start Automated Scheduler** (24-hour sync):
```bash
python scheduler.py
```

4. **Launch Analytics Dashboard**:
```bash
streamlit run dashboard.py
```
Access dashboard at: http://localhost:8501

### Docker Deployment

```bash
docker-compose up -d
```

Services:
- API: http://localhost:8000
- Dashboard: http://localhost:8501

## API Documentation

### Endpoints

#### GET /vehicles
Returns all active vehicles with pagination.

**Query Parameters:**
- `status` (default: "active"): Filter by status
- `skip` (default: 0): Number of records to skip
- `limit` (default: 100): Maximum records to return

**Response:**
```json
[
  {
    "id": 1,
    "vin": "KL79MRSL5PB205624",
    "title": "2023 Chevrolet Trailblazer",
    "price": 21995.0,
    "year": 2023,
    "mileage": 51538.0,
    "fuel_type": "Gasoline",
    "transmission": "Automatic",
    "model": "Trailblazer",
    "predicted_price": 22450.0,
    "status": "active"
  }
]
```

#### GET /vehicles/{vehicle_id}/predict
Get predicted price for a specific vehicle.

**Response:**
```json
{
  "vehicle_id": 1,
  "vin": "KL79MRSL5PB205624",
  "actual_price": 21995.0,
  "predicted_price": 22450.0,
  "difference": -455.0
}
```

#### GET /sync-status
Returns last sync information.

**Response:**
```json
{
  "last_sync": "2025-02-06T00:00:00Z",
  "vehicles_added": 3,
  "vehicles_removed": 1,
  "vehicles_updated": 5,
  "total_active": 45,
  "status": "success"
}
```

#### POST /trigger-sync
Manually trigger a scrape and sync cycle.

**Response:**
```json
{
  "message": "Sync triggered successfully",
  "status": "processing"
}
```

#### GET /ml-metrics
Get ML model performance metrics.

**Response:**
```json
{
  "mae": 1250.50,
  "rmse": 1580.25,
  "r2_score": 0.92,
  "model_trained": true
}
```

## ML Model Details

### Model: XGBoost Regressor

**Features:**
- Year (numeric)
- Mileage (numeric)
- Model (categorical - one-hot encoded)
- Fuel Type (categorical - one-hot encoded)
- Transmission (categorical - one-hot encoded)

**Training Process:**
1. Data cleaning and preprocessing
2. Feature engineering and encoding
3. Train-test split (80/20)
4. Model training with XGBoost
5. Hyperparameter tuning
6. Model evaluation and metrics calculation
7. Model persistence (saved as `model.pkl`)

**Evaluation Metrics:**
- MAE (Mean Absolute Error): Average prediction error in dollars
- RMSE (Root Mean Square Error): Standard deviation of prediction errors
- R² Score: Proportion of variance explained by the model

**Model Retraining:**
- Automatically retrains after each sync cycle
- Updates predictions for all vehicles in database
- Saves updated model to disk

## Automation Setup

### 24-Hour Sync Trigger

The system uses APScheduler for automated synchronization:

**Configuration:**
- Interval: Every 24 hours
- Trigger: `IntervalTrigger(hours=24)`
- Actions performed:
  1. Scrape website for current inventory
  2. Compare with database records
  3. Add new vehicles
  4. Mark removed vehicles as inactive
  5. Update changed vehicle details
  6. Retrain ML model
  7. Generate predictions for all vehicles
  8. Log sync statistics

**Alternative: n8n Workflow**

An n8n workflow is provided (`n8n_workflow.json`) for visual automation:
1. Import workflow into n8n
2. Configure schedule trigger (24 hours)
3. Set API endpoint URL
4. Activate workflow

## Output Examples

### Sync Report
```json
{
  "Last Sync": "2025-02-06T00:00:00Z",
  "New Vehicles Added": 3,
  "Vehicles Removed": 1,
  "Total Active": 45
}
```

### ML Price Prediction
```json
{
  "Model Used": "XGBoost",
  "Features": ["Year", "Mileage", "Model", "Trim", "Fuel Type", "Transmission"],
  "MAE": 1250.50,
  "R2 Score": 0.92
}
```

### Automation Log
```json
{
  "Tool": "APScheduler",
  "Trigger": "Every 24 hours",
  "Actions": [
    "Scrape website for current inventory",
    "Compare with database records",
    "Add new vehicles",
    "Remove delisted vehicles",
    "Re-run ML predictions on updated data"
  ]
}
```

## Assumptions & Limitations

### Assumptions
1. Website structure remains relatively stable
2. VIN is unique identifier for vehicles
3. All prices are in the same currency
4. Mileage is in kilometers
5. Chrome browser is available for Selenium

### Limitations
1. Scraping speed limited by website response time
2. Model accuracy depends on data quality and quantity
3. Requires stable internet connection
4. Chrome WebDriver must be compatible with installed Chrome version
5. Limited to single dealership website (easily extensible)

## Error Handling

- Graceful handling of missing fields
- Retry logic for network failures
- SSL certificate error handling
- Database transaction rollback on errors
- Comprehensive logging for debugging

## Testing

Run the test scraper:
```bash
python test_scraper.py
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

All Rights Reserved - DreamTech AI Solutions

## Support

For issues or questions, please open an issue in the repository.

## Acknowledgments

- Target website: Repentigny Chevrolet
- Built as part of DreamTech AI Solutions hiring assignment
