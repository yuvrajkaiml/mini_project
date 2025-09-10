@echo off
echo Starting ShelfWise Backend Server...
cd /d C:\Projects\shelfwise\backend
echo.
echo Installing dependencies (if needed)...
pip install -r requirements.txt
echo.
echo Starting Flask API on http://localhost:5000
echo Press Ctrl+C to stop the server
echo.
python app.py
