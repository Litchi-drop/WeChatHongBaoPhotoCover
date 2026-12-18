@echo off
setlocal
if not exist "%~dp0index.html" (
  echo Extract the complete archive or open the standalone index.html file.
  pause
  exit /b 1
)
start "" "%~dp0index.html"
