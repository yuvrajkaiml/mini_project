@echo off
echo Starting ShelfWise Application...
echo.

:: Start Backend Server
echo Starting Backend Server (Flask API on port 5000)...
start "ShelfWise Backend" cmd /k "cd /d C:\Projects\shelfwise\backend && python app.py"

:: Wait a moment for backend to initialize
timeout /t 3 /nobreak > nul

:: Start Frontend Server
echo Starting Frontend Server (Web Interface on port 8080)...
start "ShelfWise Frontend" cmd /k "cd /d C:\Projects\shelfwise\frontend && python -m http.server 8080"

echo.
echo ====================================
echo ShelfWise is starting up!
echo ====================================
echo.
echo Backend API: http://localhost:5000
echo Frontend UI: http://localhost:8080
echo.
echo Open your browser and go to http://localhost:8080
echo.
echo Press any key to open the application in your browser...
pause > nul

:: Open browser
start http://localhost:8080

echo.
echo Application is running!
echo Close this window when you're done.
pause
