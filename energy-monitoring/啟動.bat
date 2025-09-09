@echo off
REM 啟動.bat
cls
echo ====================================
echo    能源監控系統 v2.0
echo ====================================
echo.
echo 啟動監控程式...
echo.

cd app
python agent.py

pause