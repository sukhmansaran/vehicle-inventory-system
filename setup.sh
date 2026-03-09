#!/bin/bash

echo "=== Vehicle Inventory System Setup ==="
echo ""

# Create virtual environment
echo "Creating virtual environment..."
python -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "Please edit .env file with your configuration"
fi

# Initialize database
echo "Initializing database..."
python -c "from database import init_db; init_db(); print('Database initialized')"

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Run: python app.py (initial setup)"
echo "3. Run: python api.py (start API server)"
echo "4. Run: python scheduler.py (start automation)"
echo "5. Run: streamlit run dashboard.py (optional dashboard)"
echo ""
