# Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Setup Environment

**Windows:**
```bash
setup.bat
```

**Linux/Mac:**
```bash
chmod +x setup.sh
./setup.sh
```

**Manual Setup:**
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

### Step 2: Configure

Edit `.env` file:
```env
DATABASE_URL=sqlite:///vehicle_inventory.db
TARGET_URL=https://www.repentignychevrolet.com/en/used-inventory
SCRAPE_INTERVAL_HOURS=24
```

### Step 3: Run Initial Setup

```bash
python app.py
```

This will:
- Initialize database
- Scrape initial vehicle data
- Train ML model
- Generate predictions

### Step 4: Start Services

**Terminal 1 - API Server:**
```bash
python api.py
```

**Terminal 2 - Scheduler (Optional):**
```bash
python scheduler.py
```

**Terminal 3 - Dashboard (Optional):**
```bash
streamlit run dashboard.py
```

### Step 5: Test the API

Open browser: `http://localhost:8000/docs`

Or use curl:

```bash
# Get all vehicles
curl http://localhost:8000/vehicles

# Get sync status
curl http://localhost:8000/sync-status

# Trigger manual sync
curl -X POST http://localhost:8000/trigger-sync

# Get ML metrics
curl http://localhost:8000/ml-metrics
```

## 📊 Access Points

- **API Documentation**: http://localhost:8000/docs
- **Dashboard**: http://localhost:8501 (if running Streamlit)
- **API Base**: http://localhost:8000

## 🧪 Testing

Test the scraper:
```bash
python test_scraper.py
```

## 🐳 Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 📝 Common Issues

### Chrome Driver Issues
- Make sure Chrome browser is installed
- The script will auto-download ChromeDriver

### Database Connection
- For SQLite: No setup needed
- For PostgreSQL: Make sure PostgreSQL is running

### Port Already in Use
```bash
# Change port in api.py or use:
uvicorn api:app --port 8001
```

## 🎯 Next Steps

1. Customize scraper logic in `scraper.py` for your target website
2. Adjust ML model features in `ml_model.py`
3. Add custom API endpoints in `api.py`
4. Deploy to cloud platform (Render, Railway, etc.)

## 📚 Documentation

See [README.md](README.md) for complete documentation.
