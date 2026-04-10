"""
管理后台API
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt
from models import db, User, Software, Account, Application
from datetime import datetime
from functools import wraps

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

def admin_required(f):
    @wraps(f)
    @jwt_required()
    def decorated_function(*args, **kwargs):
        claims = get_jwt()
        if claims.get('role') != 1:
            return jsonify({'code': 403, 'message': '需要管理员权限'}), 403
        return f(*args, **kwargs)
    return decorated_function


# ==================== 软件管理 ====================

@admin_bp.route('/software', methods=['GET'])
@admin_required
def list_software():
    """获取软件列表"""
    softwares = Software.query.order_by(Software.sort_order.desc()).all()
    result = [sw.to_dict() for sw in softwares]
    return jsonify({'code': 0, 'message': 'success', 'data': result})


@admin_bp.route('/software', methods=['POST'])
@admin_required
def create_software():
    """创建软件"""
    data = request.get_json()
    software = Software(
        name=data.get('name'),
        description=data.get('description', ''),
        icon=data.get('icon', ''),
        sms_pattern=data.get('sms_pattern', r'验证码[：:]\s*(\d{4,6})'),
        code_expire_seconds=data.get('code_expire_seconds', 300),
        max_use_minutes=data.get('max_use_minutes', 30),
        status=data.get('status', 1),
        sort_order=data.get('sort_order', 0)
    )
    db.session.add(software)
    db.session.commit()
    return jsonify({'code': 0, 'message': '创建成功', 'data': software.to_dict()})


@admin_bp.route('/software/<int:software_id>', methods=['PUT'])
@admin_required
def update_software(software_id):
    """更新软件"""
    software = Software.query.get(software_id)
    if not software:
        return jsonify({'code': 1, 'message': '软件不存在'}), 404

    data = request.get_json()
    for key in ['name', 'description', 'icon', 'sms_pattern', 'code_expire_seconds',
                'max_use_minutes', 'status', 'sort_order']:
        if key in data:
            setattr(software, key, data[key])

    db.session.commit()
    return jsonify({'code': 0, 'message': '更新成功', 'data': software.to_dict()})


@admin_bp.route('/software/<int:software_id>', methods=['DELETE'])
@admin_required
def delete_software(software_id):
    """删除软件"""
    software = Software.query.get(software_id)
    if not software:
        return jsonify({'code': 1, 'message': '软件不存在'}), 404

    db.session.delete(software)
    db.session.commit()
    return jsonify({'code': 0, 'message': '删除成功'})


# ==================== 账号管理 ====================

@admin_bp.route('/account', methods=['GET'])
@admin_required
def list_accounts():
    """获取账号列表"""
    software_id = request.args.get('software_id')
    query = Account.query
    if software_id:
        query = query.filter_by(software_id=software_id)

    accounts = query.all()
    result = [acc.to_dict(show_phone=True) for acc in accounts]
    return jsonify({'code': 0, 'message': 'success', 'data': result})


@admin_bp.route('/account', methods=['POST'])
@admin_required
def create_account():
    """创建账号"""
    data = request.get_json()
    account = Account(
        software_id=data.get('software_id'),
        phone=data.get('phone'),
        nickname=data.get('nickname', ''),
        status=data.get('status', 0),
        priority=data.get('priority', 0)
    )
    db.session.add(account)
    db.session.commit()
    return jsonify({'code': 0, 'message': '创建成功', 'data': account.to_dict(show_phone=True)})


@admin_bp.route('/account/<int:account_id>', methods=['PUT'])
@admin_required
def update_account(account_id):
    """更新账号"""
    account = Account.query.get(account_id)
    if not account:
        return jsonify({'code': 1, 'message': '账号不存在'}), 404

    data = request.get_json()
    for key in ['software_id', 'phone', 'nickname', 'status', 'priority']:
        if key in data:
            setattr(account, key, data[key])

    db.session.commit()
    return jsonify({'code': 0, 'message': '更新成功', 'data': account.to_dict(show_phone=True)})


@admin_bp.route('/account/<int:account_id>', methods=['DELETE'])
@admin_required
def delete_account(account_id):
    """删除账号"""
    account = Account.query.get(account_id)
    if not account:
        return jsonify({'code': 1, 'message': '账号不存在'}), 404

    db.session.delete(account)
    db.session.commit()
    return jsonify({'code': 0, 'message': '删除成功'})


@admin_bp.route('/account/<int:account_id>/release', methods=['POST'])
@admin_required
def force_release_account(account_id):
    """强制释放账号"""
    account = Account.query.get(account_id)
    if not account:
        return jsonify({'code': 1, 'message': '账号不存在'}), 404

    if account.status == 1:
        # 结束当前申请
        application = Application.query.filter_by(
            account_id=account_id,
            status=1
        ).first()

        if application:
            application.status = 2
            application.end_time = datetime.utcnow()
            if application.start_time:
                application.duration = int((datetime.utcnow() - application.start_time).total_seconds() / 60)

        # 释放账号
        account.status = 0
        account.current_user_id = None
        account.expire_time = None
        db.session.commit()

    return jsonify({'code': 0, 'message': '已强制释放'})


# ==================== 用户管理 ====================

@admin_bp.route('/user', methods=['GET'])
@admin_required
def list_users():
    """获取用户列表"""
    users = User.query.order_by(User.created_at.desc()).all()
    result = [user.to_dict() for user in users]
    return jsonify({'code': 0, 'message': 'success', 'data': result})


@admin_bp.route('/user', methods=['POST'])
@admin_required
def create_user():
    """创建用户"""
    data = request.get_json()
    user = User(
        name=data.get('name'),
        department=data.get('department', ''),
        phone=data.get('phone', ''),
        email=data.get('email', ''),
        role=data.get('role', 0)
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({'code': 0, 'message': '创建成功', 'data': user.to_dict()})


@admin_bp.route('/user/<int:user_id>', methods=['PUT'])
@admin_required
def update_user(user_id):
    """更新用户"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({'code': 1, 'message': '用户不存在'}), 404

    data = request.get_json()
    for key in ['name', 'department', 'phone', 'email', 'role']:
        if key in data:
            setattr(user, key, data[key])

    db.session.commit()
    return jsonify({'code': 0, 'message': '更新成功', 'data': user.to_dict()})


@admin_bp.route('/user/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    """删除用户"""
    user = User.query.get(user_id)
    if not user:
        return jsonify({'code': 1, 'message': '用户不存在'}), 404

    db.session.delete(user)
    db.session.commit()
    return jsonify({'code': 0, 'message': '删除成功'})


# ==================== 申请管理 ====================

@admin_bp.route('/application', methods=['GET'])
@admin_required
def list_applications():
    """获取申请列表"""
    status = request.args.get('status')
    query = Application.query

    if status is not None:
        query = query.filter_by(status=int(status))

    applications = query.order_by(Application.created_at.desc()).limit(50).all()
    result = [app.to_dict() for app in applications]
    return jsonify({'code': 0, 'message': 'success', 'data': result})
