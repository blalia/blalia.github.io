@echo off
setlocal
cd /d "%~dp0"
python _src\build.py
if errorlevel 1 exit /b %errorlevel%
python _src\verify.py
exit /b %errorlevel%
