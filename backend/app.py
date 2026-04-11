"""
软件账号共享管理系统 - 主应用入口
"""
import os
from pathlib import Path

from dotenv import load_dotenv

# 加载项目根目录 .env（本地直接运行 backend 时也能读到 ../.env）
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import config
from models import db
from routes import software_bp, application_bp, otp_bp, stats_bp, admin_bp
from routes.auth import auth_bp


def create_app(config_name='default'):
    """创建Flask应用"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # 初始化扩展
    db.init_app(app)
    CORS(app)
    JWTManager(app)

    # 注册蓝图
    app.register_blueprint(auth_bp)       # 飞书认证（优先注册，无需鉴权）
    app.register_blueprint(software_bp)
    app.register_blueprint(application_bp)
    app.register_blueprint(otp_bp)
    app.register_blueprint(stats_bp)
    app.register_blueprint(admin_bp)

    # 创建数据库表
    with app.app_context():
        try:
            db.create_all()
            _migrate_user_table()  # 安全地添加新字段（已有数据不影响）
            init_demo_data()
        except Exception as e:
            print(f"Database initialization info: {e}")

    return app


def _migrate_user_table():
    """SQLite 无法直接 ALTER COLUMN，用 ADD COLUMN 平滑添加新字段"""
    from sqlalchemy import text
    migrations = [
        "ALTER TABLE user ADD COLUMN feishu_open_id VARCHAR(100)",
        "ALTER TABLE user ADD COLUMN feishu_union_id VARCHAR(100)",
    ]
    for sql in migrations:
        try:
            db.session.execute(text(sql))
            db.session.commit()
        except Exception:
            # 字段已存在则跳过
            db.session.rollback()



def init_demo_data():
    """初始化演示数据"""
    from models import User, Software, Account

    # 检查是否已有数据
    if User.query.count() > 0:
        return

    # 创建测试用户
    users = [
        User(id=1, name='张三', department='产品部', phone='13800000001', role=1),
        User(id=2, name='李四', department='研发部', phone='13800000002', role=0),
        User(id=3, name='王五', department='设计部', phone='13800000003', role=0),
        User(id=4, name='赵六', department='运营部', phone='13800000004', role=0),
        User(id=5, name='钱七', department='市场部', phone='13800000005', role=0),
    ]
    for user in users:
        db.session.add(user)

    # 创建软件
    softwares = [
        Software(
            id=1,
            name='设计软件A',
            description='专业设计软件，支持多种格式导出，适合UI设计和原型制作',
            icon='🎨',
            sms_pattern=r'【设计软件A】验证码[：:]\s*(\d{6})',
            code_expire_seconds=300,
            max_use_minutes=30,
            status=1,
            sort_order=100
        ),
        Software(
            id=2,
            name='办公软件B',
            description='企业办公协作平台，支持文档编辑、表格处理、演示制作',
            icon='📄',
            sms_pattern=r'验证码[：:]\s*(\d{4})',
            code_expire_seconds=300,
            max_use_minutes=60,
            status=1,
            sort_order=90
        ),
        Software(
            id=3,
            name='协作软件C',
            description='团队协作与项目管理工具，支持任务分配、进度跟踪',
            icon='📊',
            sms_pattern=r'您的验证码是[：:]\s*(\d{6})',
            code_expire_seconds=300,
            max_use_minutes=45,
            status=1,
            sort_order=80
        ),
    ]
    for sw in softwares:
        db.session.add(sw)

    # 创建账号
    accounts = [
        # 设计软件A的账号
        Account(id=1, software_id=1, phone='13811110001', nickname='设计账号1', status=0, priority=1),
        Account(id=2, software_id=1, phone='13811110002', nickname='设计账号2', status=0, priority=0),
        Account(id=3, software_id=1, phone='13811110003', nickname='设计账号3', status=0, priority=0),
        # 办公软件B的账号
        Account(id=4, software_id=2, phone='13822220001', nickname='办公账号1', status=0, priority=1),
        Account(id=5, software_id=2, phone='13822220002', nickname='办公账号2', status=0, priority=0),
        Account(id=6, software_id=2, phone='13822220003', nickname='办公账号3', status=0, priority=0),
        # 协作软件C的账号
        Account(id=7, software_id=3, phone='13833330001', nickname='协作账号1', status=0, priority=1),
        Account(id=8, software_id=3, phone='13833330002', nickname='协作账号2', status=0, priority=0),
    ]
    for acc in accounts:
        db.session.add(acc)

    db.session.commit()
    print("演示数据初始化完成")


def _resolve_config_name():
    env = os.environ.get('FLASK_ENV', 'development')
    return env if env in config else 'default'


app = create_app(_resolve_config_name())


if __name__ == '__main__':
    env = os.environ.get('FLASK_ENV', 'development')
    print("=" * 50)
    print("软件账号共享管理系统 - 后端服务")
    print("=" * 50)
    print("API地址: http://0.0.0.0:5000")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=(env == 'development'))
