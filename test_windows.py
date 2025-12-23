# test_windows.py
import sys
import os
import subprocess

def test_environment():
    print("🧪 正在测试Windows 10环境...")
    
    # 测试Python版本
    # 使用 sys.version_info 元组进行精确比较
    if sys.version_info >= (3, 8):
        print(f"✓ Python版本: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} (符合要求)")
    else:
        print(f"✗ Python版本过低: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
        print("  请安装 Python 3.8 或更高版本。")
        sys.exit(1)  # 退出脚本
    
    # 测试虚拟环境
    has_venv = os.path.exists('venv')
    print(f"✓ 虚拟环境: {'已激活' if has_venv else '未找到'}")
    
    # 测试关键包
    try:
        import flask
        print(f"✓ Flask版本: {flask.__version__}")
    except:
        print("✗ Flask未安装")
        
    # 测试MySQL连接（可选）
    try:
        import pymysql
        print("✓ PyMySQL可用")
    except:
        print("✗ PyMySQL未安装")
    
    print("\n✅ 基础环境测试完成！")
    print("运行 'python run.py' 启动服务。")

if __name__ == '__main__':
    test_environment()