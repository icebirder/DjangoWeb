from flask import Blueprint, jsonify, request, current_app
from sqlalchemy import text  # 新增导入
from app.services import DataManager
import time

bp = Blueprint('api', __name__)

@bp.route('/')
def index():
    """API根路径"""
    return jsonify({
        'service': 'Booking Data API',
        'version': '1.0.0',
        'endpoints': {
            '/api/booking': 'GET - 获取预订数据',
            '/api/booking/refresh': 'POST - 刷新预订数据',
            '/api/health': 'GET - 健康检查',
            '/api/stats': 'GET - 系统统计',
        }
    })

@bp.route('/api/booking', methods=['GET'])
def get_booking_data():
    """
    获取预订数据
    前端每次显示页面时调用，数据会打印到后端console
    """
    start_time = time.time()
    
    # 初始化DataManager
    data_manager = DataManager(current_app.config['DATA_FILE_PATH'])
    
    # 检查是否强制刷新
    force_refresh = request.args.get('refresh', '').lower() == 'true'
    
    # 获取数据
    data, source = data_manager.get_booking_data(force_refresh)
    
    # 计算处理时间
    processing_time = round((time.time() - start_time) * 1000, 2)  # 毫秒
    
    # 打印到控制台（模拟前端console.log）
    print(f"\n{'='*60}")
    print(f"[Booking API Called]")
    print(f"  Time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Method: {request.method}")
    print(f"  Source: {source}")
    print(f"  Processing Time: {processing_time}ms")
    print(f"  Ship Reference: {data.get('shipReference')}")
    print(f"  Segments Count: {len(data.get('segments', []))}")
    print(f"  Data Expired: {data.get('_cache', {}).get('is_expired', 'N/A')}")
    print(f"{'='*60}\n")
    
    # 构建响应
    response = {
        "status": "success",
        "timestamp": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        "data_source": source,
        "processing_time_ms": processing_time,
        "data": data
    }
    
    return jsonify(response), 200

@bp.route('/api/booking/refresh', methods=['POST'])
def refresh_booking_data():
    """手动刷新数据"""
    data_manager = DataManager(current_app.config['DATA_FILE_PATH'])
    
    result = data_manager.refresh_data()
    
    print(f"[手动刷新] 结果: {result['status']}, 来源: {result['source']}")
    
    return jsonify(result), 200

@bp.route('/api/health', methods=['GET'])
def health_check():
    """健康检查端点"""
    from app import db
    from app.models import BookingCache
    
    try:
        # 测试数据库连接
        db.session.execute(text('SELECT 1'))
        db_ok = True
    except Exception as e:
        db_ok = False
        db_error = str(e)
    
    # 测试数据文件
    import os
    data_file = current_app.config['DATA_FILE_PATH']
    file_ok = os.path.exists(data_file)
    
    status = 'healthy' if db_ok and file_ok else 'unhealthy'
    
    response = {
        "status": status,
        "timestamp": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        "checks": {
            "database": {
                "status": "ok" if db_ok else "error",
                "error": None if db_ok else db_error
            },
            "data_file": {
                "status": "ok" if file_ok else "error",
                "path": data_file,
                "exists": file_ok
            }
        }
    }
    
    return jsonify(response), 200 if status == 'healthy' else 503

@bp.route('/api/stats', methods=['GET'])
def get_stats():
    """获取系统统计信息"""
    data_manager = DataManager(current_app.config['DATA_FILE_PATH'])
    
    stats = data_manager.get_system_info()
    
    return jsonify({
        "status": "success",
        "timestamp": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        "stats": stats
    }), 200

@bp.errorhandler(404)
def not_found(error):
    return jsonify({
        "status": "error",
        "message": "资源不存在",
        "error": str(error)
    }), 404

@bp.errorhandler(500)
def internal_error(error):
    return jsonify({
        "status": "error",
        "message": "服务器内部错误",
        "error": str(error)[:100]  # 只返回前100个字符避免泄露敏感信息
    }), 500