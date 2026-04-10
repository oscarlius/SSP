"""
数据库模型定义
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    """用户表"""
    __tablename__ = 'user'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    avatar_url = db.Column(db.String(255), default='')
    department = db.Column(db.String(50), default='')
    phone = db.Column(db.String(20), default='')
    email = db.Column(db.String(100), default='')
    role = db.Column(db.SmallInteger, default=0)  # 0-普通用户 1-管理员
    # 飞书身份标识
    feishu_open_id = db.Column(db.String(100), unique=True, nullable=True)
    feishu_union_id = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关联
    applications = db.relationship('Application', backref='user', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'avatar_url': self.avatar_url,
            'department': self.department,
            'phone': self.phone,
            'email': self.email,
            'role': self.role,
            'feishu_open_id': self.feishu_open_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login_at': self.last_login_at.isoformat() if self.last_login_at else None
        }


class Software(db.Model):
    """软件表"""
    __tablename__ = 'software'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, default='')
    icon = db.Column(db.String(255), default='')
    sms_pattern = db.Column(db.String(255), default=r'验证码[：:]\s*(\d{4,6})')
    code_expire_seconds = db.Column(db.Integer, default=300)
    max_use_minutes = db.Column(db.Integer, default=30)
    status = db.Column(db.SmallInteger, default=1)  # 1-启用 0-禁用
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关联
    accounts = db.relationship('Account', backref='software', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'icon': self.icon,
            'max_use_minutes': self.max_use_minutes,
            'status': self.status,
            'sort_order': self.sort_order,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Account(db.Model):
    """账号表"""
    __tablename__ = 'account'

    id = db.Column(db.Integer, primary_key=True)
    software_id = db.Column(db.Integer, db.ForeignKey('software.id'), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    nickname = db.Column(db.String(50), default='')
    status = db.Column(db.SmallInteger, default=0)  # 0-空闲 1-使用中 2-维护中
    priority = db.Column(db.Integer, default=0)
    current_user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    expire_time = db.Column(db.DateTime, nullable=True)
    total_use_count = db.Column(db.Integer, default=0)
    total_use_time = db.Column(db.Integer, default=0)  # 分钟
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关联
    current_user = db.relationship('User', backref='current_accounts')

    def to_dict(self, show_phone=False):
        phone = self.phone
        if not show_phone:
            # 脱敏处理
            phone = self.phone[:3] + '****' + self.phone[-4:] if len(self.phone) >= 7 else self.phone

        return {
            'id': self.id,
            'software_id': self.software_id,
            'phone': phone,
            'full_phone': self.phone if show_phone else None,
            'nickname': self.nickname,
            'status': self.status,
            'status_text': ['空闲', '使用中', '维护中'][self.status] if self.status < 3 else '未知',
            'priority': self.priority,
            'current_user_id': self.current_user_id,
            'current_user_name': self.current_user.name if self.current_user else None,
            'expire_time': self.expire_time.isoformat() if self.expire_time else None,
            'total_use_count': self.total_use_count,
            'total_use_time': self.total_use_time,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Application(db.Model):
    """申请表"""
    __tablename__ = 'application'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    account_id = db.Column(db.Integer, db.ForeignKey('account.id'), nullable=True)
    software_id = db.Column(db.Integer, db.ForeignKey('software.id'), nullable=False)
    status = db.Column(db.SmallInteger, default=0)  # 0-排队中 1-使用中 2-已完成 3-已取消
    queue_position = db.Column(db.Integer, default=0)
    reason = db.Column(db.String(255), default='')
    allocated_at = db.Column(db.DateTime, nullable=True)
    start_time = db.Column(db.DateTime, nullable=True)
    end_time = db.Column(db.DateTime, nullable=True)
    duration = db.Column(db.Integer, default=0)  # 分钟
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关联
    account = db.relationship('Account', backref='applications')
    software = db.relationship('Software', backref='applications')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': self.user.name if self.user else None,
            'account_id': self.account_id,
            'account_phone': self.account.phone if self.account else None,
            'software_id': self.software_id,
            'software_name': self.software.name if self.software else None,
            'status': self.status,
            'status_text': ['排队中', '使用中', '已完成', '已取消'][self.status] if self.status < 4 else '未知',
            'queue_position': self.queue_position,
            'reason': self.reason,
            'allocated_at': self.allocated_at.isoformat() if self.allocated_at else None,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'duration': self.duration,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class OtpCode(db.Model):
    """口令表"""
    __tablename__ = 'otp_code'

    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.Integer, db.ForeignKey('account.id'), nullable=False)
    code = db.Column(db.String(10), nullable=False)
    source_phone = db.Column(db.String(20), default='')
    sms_content = db.Column(db.Text, default='')
    received_at = db.Column(db.DateTime, default=datetime.utcnow)
    expire_at = db.Column(db.DateTime, nullable=True)
    used_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    status = db.Column(db.SmallInteger, default=0)  # 0-有效 1-已使用 2-已过期

    # 关联
    account = db.relationship('Account', backref='otp_codes')
    user = db.relationship('User', backref='used_codes')

    def to_dict(self):
        return {
            'id': self.id,
            'account_id': self.account_id,
            'code': self.code,
            'source_phone': self.source_phone,
            'received_at': self.received_at.isoformat() if self.received_at else None,
            'expire_at': self.expire_at.isoformat() if self.expire_at else None,
            'status': self.status,
            'status_text': ['有效', '已使用', '已过期'][self.status] if self.status < 3 else '未知'
        }


class UserStatistics(db.Model):
    """用户统计表"""
    __tablename__ = 'user_statistics'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    software_id = db.Column(db.Integer, db.ForeignKey('software.id'), nullable=True)
    use_count = db.Column(db.Integer, default=0)
    total_time = db.Column(db.Integer, default=0)  # 分钟
    period_type = db.Column(db.SmallInteger, default=0)  # 0-总计 1-日 2-周 3-月
    period_value = db.Column(db.String(20), default='')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关联
    user = db.relationship('User', backref='statistics')
    software = db.relationship('Software', backref='user_statistics')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'user_name': self.user.name if self.user else None,
            'software_id': self.software_id,
            'use_count': self.use_count,
            'total_time': self.total_time,
            'period_type': self.period_type,
            'period_value': self.period_value,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class SoftwareStatistics(db.Model):
    """软件统计表"""
    __tablename__ = 'software_statistics'

    id = db.Column(db.Integer, primary_key=True)
    software_id = db.Column(db.Integer, db.ForeignKey('software.id'), nullable=False)
    use_count = db.Column(db.Integer, default=0)
    total_time = db.Column(db.Integer, default=0)  # 分钟
    unique_users = db.Column(db.Integer, default=0)
    period_type = db.Column(db.SmallInteger, default=0)  # 0-总计 1-日 2-周 3-月
    period_value = db.Column(db.String(20), default='')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关联
    software = db.relationship('Software', backref='statistics')

    def to_dict(self):
        return {
            'id': self.id,
            'software_id': self.software_id,
            'software_name': self.software.name if self.software else None,
            'use_count': self.use_count,
            'total_time': self.total_time,
            'unique_users': self.unique_users,
            'period_type': self.period_type,
            'period_value': self.period_value,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
