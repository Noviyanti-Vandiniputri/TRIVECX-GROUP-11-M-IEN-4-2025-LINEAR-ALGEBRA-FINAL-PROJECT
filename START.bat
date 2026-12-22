@echo off
setlocal
cd /d "%~dp0"
title TriVecX - Linear Algebra
echo TRIVECX - Linear Algebra
echo TriVecX runs on this computer only. Keep this window open.
echo.
if not exist "app.py" goto folder
if not exist "requirements.txt" goto folder
if exist ".venv\Scripts\python.exe" goto packages
echo [1/3] Looking for Python...
py -3.12 -c "import sys" >nul 2>&1
if not errorlevel 1 (
  py -3.12 -m venv .venv
  goto packages
)
py -3 -c "import sys; assert sys.version_info >= (3,11)" >nul 2>&1
if not errorlevel 1 (
  py -3 -m venv .venv
  goto packages
)
python -c "import sys; assert sys.version_info >= (3,11)" >nul 2>&1
if errorlevel 1 goto nopy
python -m venv .venv
:packages
if not exist ".venv\Scripts\python.exe" goto fail
echo [2/3] Checking Python packages...
".venv\Scripts\python.exe" -c "import streamlit,numpy,plotly,PIL; from importlib.metadata import version; from packaging.requirements import Requirement; assert all(version(r.name) in r.specifier for r in map(Requirement,open('requirements.txt').read().splitlines()))" >nul 2>&1
if not errorlevel 1 goto start
echo The first installation requires internet access. Please wait for it to finish.
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto fail
:start
echo [3/3] Opening TriVecX in your browser. Press Ctrl+C to stop.
".venv\Scripts\python.exe" local.py
if errorlevel 1 goto fail
exit /b 0
:nopy
echo Python is unavailable. Install Python Install Manager from https://www.python.org/downloads/
echo Run pymanager install 3.12 in PowerShell, then open START.bat again.
pause
exit /b 1
:folder
echo Extract the entire ZIP file first. Keep all project files together.
pause
exit /b 1
:fail
echo Check the message above, your internet connection, Python version and project files.
echo See README.txt for detailed instructions.
pause
exit /b 1
