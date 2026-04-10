"""
软件相关API
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from models import db, Software, Account, Application
from datetime import datetime

software_bp = Blueprint('software', __name__, url_prefix='/api/software')


@software_bp.route('/list', methods=['GET'])
@jwt_required()
def get_list():
    """获取软件列表"""
    softwares = Software.query.filter_by(status=1).order_by(Software.sort_order.desc()).all()

    result = []
    for sw in softwares:
        # 统计账号状态
        accounts = Account.query.filter_by(software_id=sw.id).all()
        idle_count = len([a for a in accounts if a.status == 0])
        in_use_count = len([a for a in accounts if a.status == 1])
        queue_count = Application.query.filter_by(software_id=sw.id, status=0).count()

        sw_dict = sw.to_dict()
        sw_dict['account_count'] = len(accounts)
        sw_dict['idle_count'] = idle_count
        sw_dict['in_use_count'] = in_use_count
        sw_dict['queue_count'] = queue_count
        result.append(sw_dict)

    return jsonify({'code': 0, 'message': 'success', 'data': result})


@software_bp.route('/<int:software_id>', methods=['GET'])
@jwt_required()
def get_detail(software_id):
    """获取软件详情"""
    software = Software.query.get(software_id)
    if not software:
        return jsonify({'code': 1, 'message': '软件不存在'}), 404

    # 获取账号列表
    accounts = Account.query.filter_by(software_id=software_id).all()
    account_list = []

    for acc in accounts:
        acc_dict = acc.to_dict()
        # 获取排队人数
        queue_count = Application.query.filter_by(account_id=acc.id, status=0).count()
        acc_dict['queue_count'] = queue_count

        # 计算剩余时间
        if acc.status == 1 and acc.expire_time:
            remaining = (acc.expire_time - datetime.utcnow()).total_seconds()
            acc_dict['remaining_seconds'] = max(0, int(remaining))
        else:
            acc_dict['remaining_seconds'] = 0

        account_list.append(acc_dict)

    result = software.to_dict()
    result['accounts'] = account_list

    return jsonify({'code': 0, 'message': 'success', 'data': result})


@software_bp.route('/<int:software_id>/accounts', methods=['GET'])
@jwt_required()
def get_accounts(software_id):
    """获取软件的账号状态"""
    accounts = Account.query.filter_by(software_id=software_id).all()

    result = []
    for acc in accounts:
        acc_dict = acc.to_dict()
        # 获取排队人数
        queue_count = Application.query.filter_by(account_id=acc.id, status=0).count()
        acc_dict['queue_count'] = queue_count

        # 计算剩余时间
        if acc.status == 1 and acc.expire_time:
            remaining = (acc.expire_time - datetime.utcnow()).total_seconds()
            acc_dict['remaining_seconds'] = max(0, int(remaining))
        else:
            acc_dict['remaining_seconds'] = 0

        result.append(acc_dict)

    return jsonify({'code': 0, 'message': 'success', 'data': result})
