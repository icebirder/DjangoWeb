from app import db
from datetime import datetime
import time

class BookingCache(db.Model):
    """预订数据缓存表 - MySQL持久化存储"""
    __tablename__ = 'booking_cache'
    
    id = db.Column(db.Integer, primary_key=True)
    ship_reference = db.Column(db.String(50), unique=True, nullable=False, index=True)
    ship_token = db.Column(db.String(100), nullable=False)
    can_issue_ticket_checking = db.Column(db.Boolean, default=False)
    expiry_time = db.Column(db.BigInteger, nullable=False)  # Unix时间戳
    duration = db.Column(db.Integer, nullable=False)
    
    # 原始JSON数据
    raw_data = db.Column(db.JSON, nullable=False)
    
    # 缓存元数据
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_expired = db.Column(db.Boolean, default=False, index=True)
    hit_count = db.Column(db.Integer, default=0)  # 缓存命中次数
    
    # 索引
    __table_args__ = (
        db.Index('idx_expiry_is_expired', 'expiry_time', 'is_expired'),
    )
    
    def check_expiry(self):
        """检查数据是否过期"""
        current_time = int(time.time())
        expired = current_time >= self.expiry_time
        
        if expired != self.is_expired:
            self.is_expired = expired
            db.session.add(self)
            db.session.commit()
        
        return expired
    
    def increment_hit(self):
        """增加命中计数"""
        self.hit_count += 1
        self.updated_at = datetime.utcnow()
        db.session.commit()
    
    def to_api_format(self):
        """转换为API返回格式"""
        from app.utils import convert_to_api_format
        return convert_to_api_format(self)
    
    def __repr__(self):
        return f'<BookingCache {self.ship_reference}>'

class SystemCache(db.Model):
    """系统级通用缓存表"""
    __tablename__ = 'system_cache'
    
    id = db.Column(db.Integer, primary_key=True)
    cache_key = db.Column(db.String(255), unique=True, nullable=False, index=True)
    cache_value = db.Column(db.JSON, nullable=False)
    expiry_time = db.Column(db.BigInteger, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def is_valid(self):
        """检查缓存是否有效"""
        return int(time.time()) < self.expiry_time