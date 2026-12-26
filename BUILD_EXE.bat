@echo off
title REDLINE Optimizer Builder
cd /d "%~dp0"
echo Installing build tools...
py -m pip install --upgrade pip
py -m pip install pyinstaller psutil
echo Building REDLINE_Optimizer.exe...
py -m PyInstaller --noconfirm --clean --windowed --onefile --name REDLINE_Optimizer --collect-all psutil redline_optimizer.py
if errorlevel 1 (
  echo Build failed. Check the messages above.
  pause
  exit /b 1
)
echo Done. EXE is in the dist folder.
pause
