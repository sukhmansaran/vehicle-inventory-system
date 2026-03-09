@echo off
echo === Vehicle Inventory System Setup ===
echo.

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

REM Create .env file if it doesn't exist
if not exist .env (
    echo Creating .env file...
    copy .env.example .env
    echo Please edit .env file with your configuration
)

REM Initialize database
echo Initializing database...
python -c "from database import init_db; init_db(); print('Database initialized')"

echo.
echo === Setup Complete ===
echo.
echo Next steps:
echo 1. Edit .env file with your configuration
echo 2. Run: python app.py (initial setup)
echo 3. Run: python api.py (start API server)
echo 4. Run: python scheduler.py (start automation)
echo 5. Run: streamlit run dashboard.py (optional dashboard)
echo.
pause
