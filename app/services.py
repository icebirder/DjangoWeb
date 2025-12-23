import json
import time
import os
from typing import Dict, Tuple
from datetime import datetime
from app.cache import TwoLevelCache
from app import db
from app.models import BookingCache

class DataManager:
    """
    Data Manager - 服务层
    负责数据获取、缓存管理、时效性处理
    """
    
    def __init__(self, data_file_path=None):
        self.cache = TwoLevelCache()
        
        # 数据文件路径
        if data_file_path and os.path.exists(data_file_path):
            self.data_file_path = data_file_path
        else:
            # 默认路径
            self.data_file_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                'instance',
                'booking.json'
            )
        
        # 确保数据文件存在
        os.makedirs(os.path.dirname(self.data_file_path), exist_ok=True)
    
    def _load_from_service(self) -> Dict:
        """
        从服务层获取数据（模拟API调用）
        使用JSON文件模拟响应
        """
        try:
            # 模拟网络延迟
            time.sleep(0.1)
            
            if os.path.exists(self.data_file_path):
                with open(self.data_file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # 确保时间戳是整数
                if 'expiryTime' in data and isinstance(data['expiryTime'], str):
                    data['expiryTime'] = int(data['expiryTime'])
                
                # 添加服务层元数据
                data['_metadata'] = {
                    'source': 'service',
                    'fetched_at': datetime.utcnow().isoformat(),
                    'timestamp': int(time.time())
                }
                
                return data
            else:
                raise FileNotFoundError(f"数据文件不存在: {self.data_file_path}")
                
        except Exception as e:
            print(f"服务层数据获取失败: {e}")
            
            # 返回降级数据
            return self._get_fallback_data()
    
    def _get_fallback_data(self) -> Dict:
        """获取降级数据（当服务层失败时）"""
        return {
            "shipReference": "FALLBACK",
            "shipToken": "FALLBACK_TOKEN",
            "canIssueTicketChecking": False,
            "expiryTime": int(time.time()) + 600,  # 10分钟后过期
            "duration": 0,
            "segments": [],
            "_metadata": {
                "source": "fallback",
                "fetched_at": datetime.utcnow().isoformat(),
                "error": True
            }
        }
    
    def _validate_data_freshness(self, data: Dict) -> bool:
        """验证数据新鲜度"""
        if not data:
            return False
        
        # 检查过期时间
        expiry_time = data.get('expiryTime', 0)
        current_time = int(time.time())
        
        if current_time < expiry_time:
            print(f"数据已过期: {expiry_time} (当前: {current_time})")
            return False
        
        # 检查必要字段
        required_fields = ['shipReference', 'shipToken', 'expiryTime', 'segments']
        for field in required_fields:
            if field not in data:
                print(f"缺少必要字段: {field}")
                return False
        
        return True
    
    def get_booking_data(self, force_refresh: bool = False) -> Tuple[Dict, str]:
        """
        获取预订数据（主入口）
        返回: (数据字典, 来源描述)
        来源: memory_cache, database_cache, service, fallback
        """
        ship_reference = 'ABCDEF'  # 根据实际需求可参数化
        
        # 1. 强制刷新：绕过缓存直接获取新数据
        if force_refresh:
            print("🔄 强制刷新模式")
            self.cache.force_refresh(ship_reference)
            
            fresh_data = self._load_from_service()
            if self._validate_data_freshness(fresh_data):
                self.cache.set_booking_data(fresh_data)
                return fresh_data, 'service_forced'
            else:
                return self._get_fallback_data(), 'service_invalid'
        
        # 2. 尝试从缓存获取
        cached_data, source = self.cache.get_booking_data(ship_reference)
        
        if cached_data and self._validate_data_freshness(cached_data):
            # 缓存命中且数据有效
            return cached_data, f'{source}_cache'
        
        # 3. 缓存未命中或无效，从服务层获取
        print("⚡ 缓存未命中/无效，从服务层获取")
        fresh_data = self._load_from_service()
        
        if self._validate_data_freshness(fresh_data):
            # 服务层数据有效，更新缓存
            self.cache.set_booking_data(fresh_data)
            return fresh_data, 'service_fresh'
        else:
            # 服务层数据无效，使用降级数据
            fallback_data = self._get_fallback_data()
            self.cache.set_booking_data(fallback_data)
            return fallback_data, 'fallback'
    
    def refresh_data(self) -> Dict:
        """手动刷新数据"""
        data, source = self.get_booking_data(force_refresh=True)
        
        return {
            "status": "success" if source not in ['fallback', 'service_invalid'] else "warning",
            "source": source,
            "timestamp": datetime.utcnow().isoformat(),
            "data": data,
            "cache_stats": self.cache.get_stats()
        }
    
    def get_system_info(self) -> Dict:
        """获取系统信息"""
        from app.models import BookingCache
        
        # 数据库统计
        db_stats = {
            'total_records': BookingCache.query.count(),
            'active_records': BookingCache.query.filter_by(is_expired=False).count(),
            'expired_records': BookingCache.query.filter_by(is_expired=True).count(),
        }
        
        # 文件信息
        file_exists = os.path.exists(self.data_file_path)
        file_info = {
            'exists': file_exists,
            'path': self.data_file_path,
        }
        
        if file_exists:
            file_info['size'] = os.path.getsize(self.data_file_path)
            file_info['modified'] = datetime.fromtimestamp(
                os.path.getmtime(self.data_file_path)
            ).isoformat()
        
        return {
            'database': db_stats,
            'file': file_info,
            'cache': self.cache.get_stats(),
            'timestamp': datetime.utcnow().isoformat()
        }