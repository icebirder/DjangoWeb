# init_db.py
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from sqlalchemy import text

app = create_app()

with app.app_context():
    from app import db
    try:
        print("🔄 正在初始化数据库...")
        
        # 创建所有表（如果不存在）
        db.create_all()
        print("✅ 数据库表创建完成")
        
        # 测试数据库连接（使用 text()）
        db.session.execute(text('SELECT 1'))
        print("✅ 数据库连接测试通过")
        
        print("🎉 数据库初始化成功！")
        
    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")
        sys.exit(1)