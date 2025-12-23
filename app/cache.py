import time
import threading
from typing import Any, Optional, Tuple
from app import db
from app.models import BookingCache, SystemCache

class TwoLevelCache:
    """
    两级缓存系统：
    1. 内存缓存（快速访问）
    2. MySQL持久化缓存（数据安全）
    """
    
    def __init__(self):
        # 内存缓存字典
        self._memory_cache = {}
        self._cache_expiry = {}
        self._lock = threading.Lock()
        
        # 缓存统计
        self.stats = {
            'memory_hits': 0,
            'database_hits': 0,
            'misses': 0
        }
    
    def get_booking_data(self, ship_reference: str = 'ABCDEF') -> Tuple[Optional[dict], str]:
        """
        获取预订数据
        返回: (数据, 来源) 来源: 'memory' | 'database' | 'none'
        """
        cache_key = f"booking_{ship_reference}"
        
        # 1. 检查内存缓存
        with self._lock:
            if cache_key in self._memory_cache:
                expiry = self._cache_expiry.get(cache_key, 0)
                if time.time() < expiry:
                    self.stats['memory_hits'] += 1
                    return self._memory_cache[cache_key], 'memory'
        
        # 2. 检查数据库缓存
        try:
            booking_cache = BookingCache.query.filter_by(
                ship_reference=ship_reference,
                is_expired=False
            ).first()
            
            if booking_cache:
                # 检查时效性
                if not booking_cache.check_expiry():
                    data = booking_cache.to_api_format()
                    
                    # 更新内存缓存
                    remaining_ttl = max(60, booking_cache.expiry_time - int(time.time()))
                    with self._lock:
                        self._memory_cache[cache_key] = data
                        self._cache_expiry[cache_key] = time.time() + min(remaining_ttl, 300)
                    
                    # 更新命中计数
                    booking_cache.increment_hit()
                    
                    self.stats['database_hits'] += 1
                    return data, 'database'
        except Exception as e:
            print(f"数据库缓存查询错误: {e}")
        
        self.stats['misses'] += 1
        return None, 'none'
    
    def set_booking_data(self, data: dict) -> BookingCache:
        """设置预订数据缓存"""
        ship_reference = data.get('shipReference', 'UNKNOWN')
        cache_key = f"booking_{ship_reference}"
        
        # 保存到数据库
        booking_cache = BookingCache.query.filter_by(
            ship_reference=ship_reference
        ).first()
        
        if not booking_cache:
            booking_cache = BookingCache(ship_reference=ship_reference)
        
        # 更新数据
        booking_cache.ship_token = data.get('shipToken', '')
        booking_cache.can_issue_ticket_checking = data.get('canIssueTicketChecking', False)
        booking_cache.expiry_time = data.get('expiryTime', 0)
        booking_cache.duration = data.get('duration', 0)
        booking_cache.raw_data = data
        booking_cache.is_expired = False
        
        db.session.add(booking_cache)
        db.session.commit()
        
        # 更新内存缓存
        with self._lock:
            self._memory_cache[cache_key] = data
            self._cache_expiry[cache_key] = time.time() + 300  # 5分钟TTL
        
        return booking_cache
    
    def force_refresh(self, ship_reference: str = 'ABCDEF'):
        """强制刷新缓存"""
        cache_key = f"booking_{ship_reference}"
        
        # 清除内存缓存
        with self._lock:
            if cache_key in self._memory_cache:
                del self._memory_cache[cache_key]
            if cache_key in self._cache_expiry:
                del self._cache_expiry[cache_key]
        
        # 标记数据库缓存为过期
        booking_cache = BookingCache.query.filter_by(
            ship_reference=ship_reference
        ).first()
        
        if booking_cache:
            booking_cache.is_expired = True
            db.session.commit()
    
    def get_stats(self) -> dict:
        """获取缓存统计"""
        total = self.stats['memory_hits'] + self.stats['database_hits'] + self.stats['misses']
        
        if total > 0:
            hit_rate = (self.stats['memory_hits'] + self.stats['database_hits']) / total * 100
        else:
            hit_rate = 0
        
        return {
            **self.stats,
            'total_requests': total,
            'hit_rate_percent': round(hit_rate, 2),
            'memory_cache_size': len(self._memory_cache)
        }