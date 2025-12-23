import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

from app import create_app

app = create_app()

if __name__ == '__main__':
    # 启动Flask开发服务器
    print("=" * 60)
    print("Booking Data Service")
    print("=" * 60)
    print(f"Environment: {'Development' if app.config['DEBUG'] else 'Production'}")
    print(f"Database: {app.config['SQLALCHEMY_DATABASE_URI'].split('@')[-1]}")
    print(f"Data File: {app.config['DATA_FILE_PATH']}")
    print("=" * 60)
    print("API Endpoints:")
    print("  GET  /              - API文档")
    print("  GET  /api/booking   - 获取预订数据")
    print("  POST /api/booking/refresh - 刷新数据")
    print("  GET  /api/health    - 健康检查")
    print("  GET  /api/stats     - 系统统计")
    print("=" * 60)
    print(f"Server starting on http://localhost:5000")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=app.config['DEBUG'],
        threaded=True
    )