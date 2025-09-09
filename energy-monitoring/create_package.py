# create_package.py
import os
import shutil
import zipfile
from pathlib import Path

def create_deployment_package():
    """建立部署包"""
    
    package_name = "EnergyMonitor_v2.0"
    
    # 清理舊包
    if os.path.exists(package_name):
        shutil.rmtree(package_name)
    if os.path.exists(f"{package_name}.zip"):
        os.remove(f"{package_name}.zip")
    
    # 建立目錄結構
    os.makedirs(f"{package_name}/app")
    os.makedirs(f"{package_name}/data")
    os.makedirs(f"{package_name}/logs")
    os.makedirs(f"{package_name}/web")
    
    # 複製檔案
    files_to_copy = {
        "agent.py": f"{package_name}/app/agent.py",
        "config.yaml": f"{package_name}/config.yaml",
        "dashboard.html": f"{package_name}/web/dashboard.html",
        "安裝.bat": f"{package_name}/安裝.bat",
        "啟動.bat": f"{package_name}/啟動.bat",
        "install.sh": f"{package_name}/install.sh",
        "start.sh": f"{package_name}/start.sh",
    }
    
    for src, dst in files_to_copy.items():
        if os.path.exists(src):
            shutil.copy(src, dst)
            print(f"✓ 複製 {src}")
    
    # 建立requirements.txt
    with open(f"{package_name}/requirements.txt", 'w') as f:
        f.write("psutil>=5.9.0\n")
        f.write("pyyaml>=6.0\n")
    
    # 建立README
    with open(f"{package_name}/README.txt", 'w', encoding='utf-8') as f:
        f.write("""
能源監控系統 v2.0
================

【Windows安裝步驟】
1. 執行 "安裝.bat"
2. 執行 "啟動.bat"
3. 開啟 web/dashboard.html 查看儀表板

【Linux/Mac安裝步驟】
1. chmod +x install.sh
2. ./install.sh
3. ./start.sh

【資料輸出】
- CSV檔案: data/目錄
- 即時JSON: data/realtime.json
- 日誌: logs/agent.log

【配置修改】
編輯 config.yaml 調整設定

技術支援: energy-monitor@example.com
""")
    
    # 打包成ZIP
    print("\n正在打包...")
    with zipfile.ZipFile(f"{package_name}.zip", 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(package_name):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, os.path.dirname(package_name))
                zf.write(file_path, arcname)
    
    # 清理臨時目錄
    shutil.rmtree(package_name)
    
    print(f"\n✅ 部署包建立完成: {package_name}.zip")
    print(f"📦 檔案大小: {os.path.getsize(f'{package_name}.zip') / 1024:.2f} KB")
    
if __name__ == "__main__":
    create_deployment_package()# create_package.py
import os
import shutil
import zipfile
from pathlib import Path

def create_deployment_package():
    """建立部署包"""
    
    package_name = "EnergyMonitor_v2.0"
    
    # 清理舊包
    if os.path.exists(package_name):
        shutil.rmtree(package_name)
    if os.path.exists(f"{package_name}.zip"):
        os.remove(f"{package_name}.zip")
    
    # 建立目錄結構
    os.makedirs(f"{package_name}/app")
    os.makedirs(f"{package_name}/data")
    os.makedirs(f"{package_name}/logs")
    os.makedirs(f"{package_name}/web")
    
    # 複製檔案
    files_to_copy = {
        "agent.py": f"{package_name}/app/agent.py",
        "config.yaml": f"{package_name}/config.yaml",
        "dashboard.html": f"{package_name}/web/dashboard.html",
        "安裝.bat": f"{package_name}/安裝.bat",
        "啟動.bat": f"{package_name}/啟動.bat",
        "install.sh": f"{package_name}/install.sh",
        "start.sh": f"{package_name}/start.sh",
    }
    
    for src, dst in files_to_copy.items():
        if os.path.exists(src):
            shutil.copy(src, dst)
            print(f"✓ 複製 {src}")
    
    # 建立requirements.txt
    with open(f"{package_name}/requirements.txt", 'w') as f:
        f.write("psutil>=5.9.0\n")
        f.write("pyyaml>=6.0\n")
    
    # 建立README
    with open(f"{package_name}/README.txt", 'w', encoding='utf-8') as f:
        f.write("""
能源監控系統 v2.0
================

【Windows安裝步驟】
1. 執行 "安裝.bat"
2. 執行 "啟動.bat"
3. 開啟 web/dashboard.html 查看儀表板

【Linux/Mac安裝步驟】
1. chmod +x install.sh
2. ./install.sh
3. ./start.sh

【資料輸出】
- CSV檔案: data/目錄
- 即時JSON: data/realtime.json
- 日誌: logs/agent.log

【配置修改】
編輯 config.yaml 調整設定

技術支援: energy-monitor@example.com
""")
    
    # 打包成ZIP
    print("\n正在打包...")
    with zipfile.ZipFile(f"{package_name}.zip", 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(package_name):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, os.path.dirname(package_name))
                zf.write(file_path, arcname)
    
    # 清理臨時目錄
    shutil.rmtree(package_name)
    
    print(f"\n✅ 部署包建立完成: {package_name}.zip")
    print(f"📦 檔案大小: {os.path.getsize(f'{package_name}.zip') / 1024:.2f} KB")
    
if __name__ == "__main__":
    create_deployment_package()