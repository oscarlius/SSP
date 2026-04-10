"""
口令相关API
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, OtpCode, Account, Application
from datetime import datetime
import re

otp_bp = Blueprint('otp', __name__, url_prefix='/api/otp')


@otp_bp.route('/current', methods=['GET'])
@jwt_required()
def get_current():
    """获取当前账号的最新口令"""
    account_id = request.args.get('account_id')
    user_id = int(get_jwt_identity())

    if not account_id:
        return jsonify({'code': 1, 'message': '缺少account_id参数'})

    # 验证用户是否有权限查看
    application = Application.query.filter_by(
        user_id=user_id,
        account_id=account_id,
        status=1
    ).first()

    if not application:
        return jsonify({'code': 2, 'message': '无权查看该账号的口令'})

    # 获取最新有效口令
    otp = OtpCode.query.filter_by(
        account_id=account_id,
        status=0
    ).order_by(OtpCode.received_at.desc()).first()

    if not otp:
        return jsonify({'code': 0, 'message': '暂无验证码', 'data': None})

    # 检查是否过期
    if otp.expire_at and otp.expire_at < datetime.utcnow():
        otp.status = 2  # 已过期
        db.session.commit()
        return jsonify({'code': 0, 'message': '验证码已过期', 'data': None})

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': otp.to_dict()
    })


@otp_bp.route('/list/<int:account_id>', methods=['GET'])
@jwt_required()
def get_list(account_id):
    """获取账号的口令历史"""
    otps = OtpCode.query.filter_by(account_id=account_id).order_by(OtpCode.received_at.desc()).limit(10).all()
    result = [otp.to_dict() for otp in otps]
    return jsonify({'code': 0, 'message': 'success', 'data': result})


@otp_bp.route('/receive', methods=['POST'])
def receive():
    """接收短信验证码（短信转发APP调用）"""
    data = request.get_json()
    phone = data.get('phone')
    sender = data.get('sender', '')
    content = data.get('content', '')
    timestamp = data.get('timestamp')

    if not phone or not content:
        return jsonify({'code': 1, 'message': '缺少必要参数'})

    # 根据手机号找到对应账号
    account = Account.query.filter_by(phone=phone).first()
    if not account:
        return jsonify({'code': 2, 'message': '未知账号'})

    # 获取软件的短信匹配规则
    from models import Software
    software = Software.query.get(account.software_id)
    pattern = software.sms_pattern if software else r'验证码[：:]\s*(\d{4,6})'

    # 解析验证码
    match = re.search(pattern, content)
    if not match:
        return jsonify({'code': 3, 'message': '无法解析验证码'})

    code = match.group(1)

    # 计算过期时间
    expire_seconds = software.code_expire_seconds if software else 300

    # 保存验证码
    otp = OtpCode(
        account_id=account.id,
        code=code,
        source_phone=phone,
        sms_content=content,
        received_at=datetime.utcnow(),
        expire_at=datetime.utcnow() + __import__('datetime').timedelta(seconds=expire_seconds),
        status=0
    )
    db.session.add(otp)
    db.session.commit()

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'parsed_code': code,
            'software': software.name if software else None,
            'expire_at': otp.expire_at.isoformat()
        }
    })


@otp_bp.route('/manual', methods=['POST'])
@jwt_required()
def manual_input():
    """手动输入验证码"""
    data = request.get_json()
    account_id = data.get('account_id')
    code = data.get('code')
    user_id = int(get_jwt_identity())

    if not account_id or not code:
        return jsonify({'code': 1, 'message': '缺少必要参数'})

    # 验证用户是否有权限
    application = Application.query.filter_by(
        user_id=user_id,
        account_id=account_id,
        status=1
    ).first()

    if not application:
        return jsonify({'code': 2, 'message': '无权操作该账号'})

    # 保存验证码
    account = Account.query.get(account_id)
    from models import Software
    software = Software.query.get(account.software_id) if account else None

    otp = OtpCode(
        account_id=account_id,
        code=code,
        source_phone=account.phone if account else '',
        sms_content='手动输入',
        received_at=datetime.utcnow(),
        expire_at=datetime.utcnow() + __import__('datetime').timedelta(
            seconds=software.code_expire_seconds if software else 300
        ),
        status=0
    )
    db.session.add(otp)
    db.session.commit()

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': otp.to_dict()
    })
