# MobileTest - Booking Data Service

A backend service for reservation data, built on Python Flask and MySQL 5.7, provides a two-level caching Data Manager.

## Features
- ✅ Data Manager服务层
- ✅ 本地持久化缓存（MySQL）
- ✅ 内存缓存加速
- ✅ 数据时效性处理
- ✅ 支持刷新机制
- ✅ REST API接口
- ✅ 完整错误处理
- ✅ 健康检查
- ✅ 系统监控统计
- 
- ✅ Data Manager service layer 
- ✅ Local persistent cache (MySQL) 
- ✅ Memory cache acceleration 
- ✅ Data timeliness processing 
- ✅ Support for refresh mechanism 
- ✅ REST API interface 
- ✅ Complete error handling 
- ✅ Health check 
- ✅ System monitoring statistics

~structure
- app/
    - __init__.py          # Flask应用工厂 Flask Application Factory
    - models.py           # 数据模型 data model
    - services.py         # DataManager service layer
    - routes.py           # API路由 API routing
    - cache.py            # 缓存层实现 cache layer implementation
    - utils.py            # 工具函数 utility function
    - instance/               # 实例文件夹（配置、数据库文件）Instance folder (configuration, database files)
      - booking.json       # 数据文件 data file
    - migrations/             # 数据库迁移（后续生成）Database migration (to be generated later)
    - tests/                  # 测试文件 test file
    - requirements.txt        # 依赖列表 dependency list
    - config.py              # 配置文件  configuration file
    - run.py                 # 启动脚本 startup script
    - README.md              # 项目说明 description

## quick start

### 1. env requirement
- Python 3.8+
- MySQL 5.7+
- pip


### 2. install dependencies
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

