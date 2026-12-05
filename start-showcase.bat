@echo off
rem EDI-1 showcase: serve the built site on this laptop (no internet needed)
rem and open it full screen. Close this window to stop the server.
title EDI-1 showcase
cd /d "%~dp0"

where node >nul 2>nul
if errorlevel 1 (
  echo Node.js was not found. Install Node.js, or open dist\index.html through any local web server.
  pause
  exit /b 1
)

if not exist "dist\index.html" (
  echo No build found, building once...
  call npm run build
  if errorlevel 1 (
    echo Build failed.
    pause
    exit /b 1
  )
)

node scripts\serve.mjs --port 4173 --open
pause
