@echo off
rem EDI-1 showcase: serve the built site on this laptop (no internet needed)
rem and open it full screen. Close this window to stop the server.
title EDI-1 showcase
cd /d "%~dp0"

where node >nul 2>nul
if errorlevel 1 (
  echo Node.js was not found, so the live site cannot start.
  if exist "docs\fallback.webm" (
    echo Opening the recorded fallback video instead.
    start "" "docs\fallback.webm"
  ) else (
    echo Install Node.js, or open dist\index.html through any local web server.
  )
  pause
  exit /b 1
)

node scripts\needs-build.mjs
if errorlevel 1 (
  if exist "dist\index.html" (
    echo The site changed since the last build, rebuilding...
    call npm run build
    if errorlevel 1 echo Rebuild failed: showing the previous build.
  ) else (
    echo No build found, building once...
    call npm run build
    if errorlevel 1 (
      echo Build failed.
      if exist "docs\fallback.webm" start "" "docs\fallback.webm"
      pause
      exit /b 1
    )
  )
)

node scripts\serve.mjs --port 4173 --open
pause
