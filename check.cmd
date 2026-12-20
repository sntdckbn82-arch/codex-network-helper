@echo off
cd /d "%~dp0"
python -B diagnose.py
if errorlevel 1 echo Run python diagnose.py --help for manual options.
pause
