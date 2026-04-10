"""
软件账号共享管理系统 - 后端配置
"""
import os
from datetime import timedelta

class Config:
    """基础配置"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'ssp-secret-key-2026'

    # 数据库配置
    db_path = os.environ.get('DATABASE_PATH') or os.path.join(os.path.dirname(__file__), 'data', 'ssp.db')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or f'sqlite:///{db_path}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT配置
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-2026'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)  # 工作日8小时

    # 飞书 OAuth 配置
    FEISHU_APP_ID = os.environ.get('FEISHU_APP_ID', '')
    FEISHU_APP_SECRET = os.environ.get('FEISHU_APP_SECRET', '')
    FEISHU_REDIRECT_URI = os.environ.get('FEISHU_REDIRECT_URI', '')

    # 应用配置
    MAX_USE_MINUTES = 30  # 默认单次最大使用时长
    CODE_EXPIRE_SECONDS = 300  # 验证码默认有效期5分钟


class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True


class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
