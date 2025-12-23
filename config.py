import os
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    # 基础配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-please-change-in-production'
    
    # MySQL 5.7 配置
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'mysql+pymysql://root:!!Yyk000@localhost:3306/booking_db?charset=utf8mb4'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_recycle': 280,
        'pool_pre_ping': True,
    }
    
    # 缓存配置
    CACHE_DEFAULT_TIMEOUT = 300  # 5分钟
    CACHE_THRESHOLD = 1000       # 内存缓存最大条目
    
    # 数据文件路径
    DATA_FILE_PATH = os.path.join(basedir, 'instance', 'booking.json')
    
    # API配置
    JSON_AS_ASCII = False  # 支持中文
    JSON_SORT_KEYS = False  # 保持JSON原始顺序

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}