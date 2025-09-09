#!/bin/bash
# install.sh
echo "===================================="
echo "   能源監控系統 v2.0 安裝程式"
echo "===================================="

# 檢查Python
if ! command -v python3 &> /dev/null; then
    echo "[錯誤] 未找到Python3"
    exit 1
fi

echo "[1/3] 檢查Python...OK"

# 安裝依賴
echo "[2/3] 安裝必要套件..."
pip3 install psutil pyyaml

# 建立資料夾
echo "[3/3] 建立資料夾..."
mkdir -p data logs

# 設定執行權限
chmod +x start.sh

echo ""
echo "===================================="
echo "   ✅ 安裝完成！"
echo "   執行 ./start.sh 開始監控"
echo "===================================="