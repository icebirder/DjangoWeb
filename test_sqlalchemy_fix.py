# test_sqlalchemy_fix.py
from app import create_app
from sqlalchemy import text

app = create_app()

with app.app_context():
    from app import db
    
    print("🧪 测试SQLAlchemy 2.0兼容性...")
    
    try:
        # 测试1: 基础查询
        result = db.session.execute(text('SELECT 1 as test_value'))
        row = result.fetchone()
        print(f"✅ 基础查询测试通过: SELECT 1 = {row.test_value}")
        
        # 测试2: 带参数的查询（推荐做法）
        result = db.session.execute(
            text('SELECT COUNT(*) as count FROM booking_cache WHERE is_expired = :expired'),
            {'expired': False}
        )
        row = result.fetchone()
        print(f"✅ 参数化查询测试通过: 有效缓存数 = {row.count}")
        
        # 测试3: 获取数据库版本
        result = db.session.execute(text('SELECT VERSION() as version'))
        row = result.fetchone()
        print(f"✅ 数据库版本: {row.version}")
        
        print("\n🎉 所有SQLAlchemy 2.0兼容性测试通过！")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()