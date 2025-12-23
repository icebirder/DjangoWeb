from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from config import config
import os

db = SQLAlchemy()
migrate = Migrate()

def create_app(config_name='default'):
    """Flask应用工厂函数"""
    app = Flask(__name__)
    
    # 加载配置
    app.config.from_object(config[config_name])
    
    # 确保实例文件夹存在
    instance_path = os.path.join(app.root_path, '../instance')
    os.makedirs(instance_path, exist_ok=True)
    
    # 初始化扩展
    db.init_app(app)
    migrate.init_app(app, db)
    
    # 注册蓝图
    from app.routes import bp
    app.register_blueprint(bp)
    
    # 创建数据库表（如果不存在）
    with app.app_context():
        db.create_all()
        
        # 确保数据文件存在
        data_file = app.config['DATA_FILE_PATH']
        if not os.path.exists(data_file):
            from app.utils import create_sample_data
            create_sample_data(data_file)
    
    return app