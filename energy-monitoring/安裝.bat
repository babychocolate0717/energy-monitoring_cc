@echo off
REM 安裝.bat
cls
echo ====================================
echo    能源監控系統 v2.0 安裝程式
echo ====================================
echo.

REM 檢查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [錯誤] 未找到Python！
    echo.
    echo 請先安裝Python:
    echo https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo [1/3] 檢查Python...OK
echo.

REM 安裝依賴
echo [2/3] 安裝必要套件...
pip install psutil pyyaml

if errorlevel 1 (
    echo [錯誤] 套件安裝失敗！
    pause
    exit /b 1
)

echo.
echo [3/3] 建立資料夾...
if not exist "data" mkdir data
if not exist "logs" mkdir logs

echo.
echo ====================================
echo    ✅ 安裝完成！
echo    執行 "啟動.bat" 開始監控
echo ====================================
pause
