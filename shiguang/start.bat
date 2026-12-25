@echo off
cd /d "%~dp0"

where node >nul 2>nul
if errorlevel 1 (
  echo.
  echo   Node.js is required to serve this project.
  echo   Install it from https://nodejs.org  ^(LTS version^)
  echo   Or run: python -m http.server 5173
  echo.
  pause
  exit /b 1
)

echo.
echo   Starting local server at http://localhost:5173 ...
start "shiguang-christmas-tree" cmd /c "node scripts\serve.mjs"
timeout /t 2 >nul
start "" http://localhost:5173

echo   Browser opened. Close the server window to stop.
timeout /t 3 >nul
