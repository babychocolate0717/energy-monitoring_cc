# app/agent.py - 完整整合版
import os
import sys
import json
import time
import csv
import logging
import statistics
import subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional
from collections import deque
import threading

# 基礎套件
try:
    import psutil
    import yaml
except ImportError:
    print("缺少必要套件，請執行：pip install psutil pyyaml")
    sys.exit(1)

# 設定日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/agent.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DataCleaner:
    """資料清洗模組（簡化版）"""
    def __init__(self):
        self.window_size = 50
        self.data_windows = {}
        self.z_score_threshold = 3
        
    def clean(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """清洗資料"""
        cleaned = data.copy()
        
        # 範圍檢查
        if cleaned.get('cpu', 0) < 0:
            cleaned['cpu'] = 0
        elif cleaned.get('cpu', 0) > 100:
            cleaned['cpu'] = 100
            
        if cleaned.get('gpu', 0) < 0:
            cleaned['gpu'] = 0
        elif cleaned.get('gpu', 0) > 500:
            cleaned['gpu'] = 500
            
        # 添加標準化資料
        cleaned['system_power_kw'] = cleaned.get('system_power', 0) / 1000
        
        # 使用模式判斷
        total_util = cleaned.get('cpu', 0) * 0.4 + cleaned.get('gpu_usage', 0) * 0.4
        if total_util < 20:
            cleaned['usage_pattern'] = 'idle'
        elif total_util < 50:
            cleaned['usage_pattern'] = 'normal'
        elif total_util < 80:
            cleaned['usage_pattern'] = 'intensive'
        else:
            cleaned['usage_pattern'] = 'peak'
            
        return cleaned

class QuotaManager:
    """額度管理模組（簡化版）"""
    def __init__(self, config):
        self.daily_limit_kwh = config.get('quota', {}).get('daily_limit_kwh', 100)
        self.warning_threshold = config.get('quota', {}).get('warning_threshold', 0.8)
        self.critical_threshold = config.get('quota', {}).get('critical_threshold', 0.95)
        self.usage_cache = {}
        
    def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """處理配額"""
        user_id = data.get('user_id', 'default')
        
        # 簡化的使用量計算
        energy_consumed_kwh = data.get('system_power_kw', 0) * (1/60)  # 每分鐘
        
        # 獲取或初始化今日使用量
        today_key = datetime.now().strftime('%Y-%m-%d')
        if today_key not in self.usage_cache:
            self.usage_cache[today_key] = {}
        
        if user_id not in self.usage_cache[today_key]:
            self.usage_cache[today_key][user_id] = 0
            
        # 更新使用量
        self.usage_cache[today_key][user_id] += energy_consumed_kwh
        daily_usage = self.usage_cache[today_key][user_id]
        
        # 計算剩餘和百分比
        daily_remaining = self.daily_limit_kwh - daily_usage
        daily_percentage = (daily_usage / self.daily_limit_kwh) * 100
        
        # 判斷警告等級
        alert_level = 'normal'
        alert_message = ''
        
        if daily_percentage >= 100:
            alert_level = 'exceeded'
            alert_message = f'配額已超出: {daily_usage:.2f}/{self.daily_limit_kwh} kWh'
        elif daily_percentage >= self.critical_threshold * 100:
            alert_level = 'critical'
            alert_message = f'配額即將用盡: {daily_percentage:.1f}%'
        elif daily_percentage >= self.warning_threshold * 100:
            alert_level = 'warning'
            alert_message = f'配額使用警告: {daily_percentage:.1f}%'
            
        return {
            'daily_usage_kwh': daily_usage,
            'daily_remaining_kwh': daily_remaining,
            'daily_percentage': daily_percentage,
            'alert_level': alert_level,
            'alert_message': alert_message
        }

class EnergyMonitor:
    """主監控程式"""
    
    def __init__(self, config_path='config.yaml'):
        # 載入配置
        self.load_config(config_path)
        
        # 初始化模組
        self.cleaner = DataCleaner()
        self.quota_manager = QuotaManager(self.config)
        
        # 設備資訊
        self.device_info = self.get_device_info()
        
        # 資料緩衝
        self.data_buffer = []
        self.csv_count = 0
        
        # 統計
        self.stats = {
            'total_records': 0,
            'start_time': datetime.now(),
            'errors': 0
        }
        
        # 上課時間
        self.class_periods = [
            ("08:10", "09:00"), ("09:10", "10:00"),
            ("10:10", "11:00"), ("11:10", "12:00"),
            ("13:25", "14:15"), ("14:20", "15:10"),
            ("15:20", "16:10"), ("16:15", "17:05")
        ]
        
        # 變化檢測
        self.previous_data = {}
        self.change_threshold = 5
        
        # 確保資料夾存在
        Path('data').mkdir(exist_ok=True)
        Path('logs').mkdir(exist_ok=True)
        
    def load_config(self, config_path):
        """載入配置"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f)
        except:
            # 預設配置
            self.config = {
                'collection_interval': 60,
                'buffer_size': 50,
                'quota': {
                    'daily_limit_kwh': 100,
                    'warning_threshold': 0.8,
                    'critical_threshold': 0.95
                }
            }
            logger.warning("使用預設配置")
    
    def get_device_info(self):
        """獲取設備資訊"""
        import platform
        import getpass
        import uuid
        
        return {
            'device_id': str(uuid.getnode()),
            'user_id': getpass.getuser(),
            'os_type': platform.system(),
            'os_version': platform.version(),
            'location': 'Taipei, Taiwan'
        }
    
    def get_gpu_info(self):
        """獲取GPU資訊"""
        try:
            # Windows
            if sys.platform == 'win32':
                result = subprocess.run(
                    ['nvidia-smi', '--query-gpu=power.draw,utilization.gpu,name', 
                     '--format=csv,noheader,nounits'],
                    capture_output=True, text=True, timeout=5
                )
                if result.returncode == 0:
                    parts = result.stdout.strip().split(', ')
                    return float(parts[0]), float(parts[1]), parts[2]
        except:
            pass
        return 0.0, 0.0, "Unknown"
    
    def is_class_time(self):
        """檢查是否為上課時間"""
        now = datetime.now().time()
        for start_str, end_str in self.class_periods:
            start = datetime.strptime(start_str, "%H:%M").time()
            end = datetime.strptime(end_str, "%H:%M").time()
            if start <= now <= end:
                return True
        return False
    
    def collect_data(self):
        """收集系統資料"""
        # CPU
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_power = cpu_percent * 0.5
        
        # GPU
        gpu_power, gpu_usage, gpu_model = self.get_gpu_info()
        
        # 記憶體
        memory = psutil.virtual_memory()
        memory_mb = memory.used / (1024 * 1024)
        
        # 磁碟IO
        disk_io = psutil.disk_io_counters()
        disk_read = getattr(disk_io, 'read_bytes', 0) / (1024 * 1024)
        disk_write = getattr(disk_io, 'write_bytes', 0) / (1024 * 1024)
        
        # 系統總功耗
        system_power = cpu_power + gpu_power + (memory_mb * 0.001)
        
        return {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'cpu': round(cpu_power, 2),
            'gpu': round(gpu_power, 2),
            'memory': round(memory_mb, 2),
            'disk_read': round(disk_read, 2),
            'disk_write': round(disk_write, 2),
            'gpu_usage': gpu_usage,
            'gpu_model': gpu_model,
            'system_power': round(system_power, 2),
            **self.device_info
        }
    
    def has_significant_change(self, data):
        """檢查是否有顯著變化"""
        if not self.previous_data:
            return True
            
        for key in ['cpu', 'gpu', 'memory']:
            if abs(data.get(key, 0) - self.previous_data.get(key, 0)) > self.change_threshold:
                return True
        return False
    
    def save_to_csv(self, data_list):
        """儲存到CSV檔案"""
        if not data_list:
            return
            
        filename = f"data/energy_data_{self.csv_count:04d}.csv"
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                if data_list:
                    writer = csv.DictWriter(f, fieldnames=data_list[0].keys())
                    writer.writeheader()
                    writer.writerows(data_list)
                    
            logger.info(f"已儲存 {len(data_list)} 筆資料到 {filename}")
            self.csv_count += 1
            
        except Exception as e:
            logger.error(f"儲存CSV失敗: {e}")
    
    def save_realtime_json(self, data):
        """儲存即時JSON（供網頁讀取）"""
        try:
            realtime_file = "data/realtime.json"
            with open(realtime_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"儲存即時資料失敗: {e}")
    
    def print_status(self, data, quota_info):
        """顯示狀態"""
        os.system('cls' if os.name == 'nt' else 'clear')
        
        print("="*60)
        print(f"⚡ 能源監控系統 v2.0 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
        
        # 系統資訊
        print(f"\n📊 系統監控:")
        print(f"  CPU功耗: {data['cpu']:.2f}W")
        print(f"  GPU功耗: {data['gpu']:.2f}W ({data['gpu_model']})")
        print(f"  記憶體: {data['memory']:.0f}MB")
        print(f"  系統總功耗: {data['system_power']:.2f}W")
        
        # 配額資訊
        print(f"\n💡 配額狀態:")
        print(f"  今日使用: {quota_info['daily_usage_kwh']:.3f} kWh")
        print(f"  今日剩餘: {quota_info['daily_remaining_kwh']:.3f} kWh")
        print(f"  使用率: {quota_info['daily_percentage']:.1f}%")
        
        if quota_info['alert_level'] != 'normal':
            print(f"\n⚠️  {quota_info['alert_message']}")
        
        # 統計
        print(f"\n📈 統計資訊:")
        print(f"  總記錄數: {self.stats['total_records']}")
        print(f"  執行時間: {datetime.now() - self.stats['start_time']}")
        print(f"  錯誤次數: {self.stats['errors']}")
        
        print("\n" + "="*60)
        print("按 Ctrl+C 停止監控...")
    
    def run(self):
        """主執行循環"""
        logger.info("能源監控系統啟動")
        
        try:
            while True:
                try:
                    # 判斷是否需要收集
                    should_collect = self.is_class_time()
                    
                    if should_collect:
                        # 收集資料
                        raw_data = self.collect_data()
                        
                        # 檢查變化
                        if self.has_significant_change(raw_data):
                            # 清洗資料
                            cleaned_data = self.cleaner.clean(raw_data)
                            
                            # 計算配額
                            quota_info = self.quota_manager.process(cleaned_data)
                            
                            # 合併資料
                            final_data = {**cleaned_data, **quota_info}
                            
                            # 加入緩衝
                            self.data_buffer.append(final_data)
                            
                            # 儲存即時資料
                            self.save_realtime_json(final_data)
                            
                            # 顯示狀態
                            self.print_status(cleaned_data, quota_info)
                            
                            # 更新統計
                            self.stats['total_records'] += 1
                            self.previous_data = raw_data
                            
                            # 批次儲存
                            if len(self.data_buffer) >= self.config.get('buffer_size', 50):
                                self.save_to_csv(self.data_buffer)
                                self.data_buffer = []
                    
                    # 等待下次收集
                    time.sleep(self.config.get('collection_interval', 60))
                    
                except KeyboardInterrupt:
                    raise
                except Exception as e:
                    logger.error(f"執行錯誤: {e}")
                    self.stats['errors'] += 1
                    time.sleep(5)
                    
        except KeyboardInterrupt:
            logger.info("收到停止信號")
            
            # 儲存剩餘資料
            if self.data_buffer:
                self.save_to_csv(self.data_buffer)
                
            logger.info("系統已停止")
            
if __name__ == "__main__":
    monitor = EnergyMonitor()
    monitor.run()