@echo off
echo Starting ShelfWise Frontend Server...
cd /d C:\Projects\shelfwise\frontend
echo.
echo Starting web server on http://localhost:8080
echo Press Ctrl+C to stop the server
echo.
python -m http.server 8080
