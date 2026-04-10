"""
统计和排行榜API
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Software, Application, UserStatistics, SoftwareStatistics
from datetime import datetime
from sqlalchemy import func

stats_bp = Blueprint('stats', __name__, url_prefix='/api/stats')


@stats_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_stats():
    """获取我的统计数据"""
    user_id = int(get_jwt_identity())
    month = datetime.utcnow().strftime('%Y-%m')

    # 获取本月统计
    month_stat = UserStatistics.query.filter_by(
        user_id=user_id,
        period_type=3,
        period_value=month
    ).first()

    # 获取总计
    total_stat = UserStatistics.query.filter_by(
        user_id=user_id,
        period_type=0,
        period_value=''
    ).first()

    # 获取排名
    month_stats = UserStatistics.query.filter_by(
        period_type=3,
        period_value=month
    ).order_by(UserStatistics.use_count.desc()).all()

    my_rank = 0
    for i, stat in enumerate(month_stats):
        if stat.user_id == int(user_id):
            my_rank = i + 1
            break

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'month': {
                'use_count': month_stat.use_count if month_stat else 0,
                'total_time': month_stat.total_time if month_stat else 0
            },
            'total': {
                'use_count': total_stat.use_count if total_stat else 0,
                'total_time': total_stat.total_time if total_stat else 0
            },
            'rank': my_rank
        }
    })


@stats_bp.route('/overview', methods=['GET'])
@jwt_required()
def get_overview():
    """获取总览统计"""
    month = datetime.utcnow().strftime('%Y-%m')

    # 本月使用次数
    month_use_count = db.session.query(func.sum(UserStatistics.use_count)).filter(
        UserStatistics.period_type == 3,
        UserStatistics.period_value == month
    ).scalar() or 0

    # 本月活跃用户数
    active_users = UserStatistics.query.filter(
        UserStatistics.period_type == 3,
        UserStatistics.period_value == month
    ).count()

    # 当前使用中
    in_use_count = Application.query.filter_by(status=1).count()

    # 当前排队中
    queue_count = Application.query.filter_by(status=0).count()

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'month_use_count': month_use_count,
            'active_users': active_users,
            'in_use_count': in_use_count,
            'queue_count': queue_count
        }
    })


@stats_bp.route('/ranking/users', methods=['GET'])
@jwt_required()
def get_user_ranking():
    """获取用户排行榜"""
    period_type = int(request.args.get('period_type', 3))  # 默认月榜
    period_value = request.args.get('period_value', datetime.utcnow().strftime('%Y-%m'))
    limit = int(request.args.get('limit', 10))

    stats = UserStatistics.query.filter_by(
        period_type=period_type,
        period_value=period_value
    ).order_by(UserStatistics.use_count.desc()).limit(limit).all()

    result = []
    for i, stat in enumerate(stats):
        item = stat.to_dict()
        item['rank'] = i + 1
        item['rank_icon'] = ['🥇', '🥈', '🥉'][i] if i < 3 else str(i + 1)
        result.append(item)

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'period_type': period_type,
            'period_value': period_value,
            'list': result
        }
    })


@stats_bp.route('/ranking/software', methods=['GET'])
@jwt_required()
def get_software_ranking():
    """获取软件热度榜"""
    period_type = int(request.args.get('period_type', 3))
    period_value = request.args.get('period_value', datetime.utcnow().strftime('%Y-%m'))
    limit = int(request.args.get('limit', 10))

    stats = SoftwareStatistics.query.filter_by(
        period_type=period_type,
        period_value=period_value
    ).order_by(SoftwareStatistics.use_count.desc()).limit(limit).all()

    result = []
    for i, stat in enumerate(stats):
        item = stat.to_dict()
        item['rank'] = i + 1
        item['rank_icon'] = ['🥇', '🥈', '🥉'][i] if i < 3 else str(i + 1)

        # 计算使用率
        software = Software.query.get(stat.software_id)
        if software:
            accounts = db.session.query(db.func.count()).filter(
                Account.software_id == software.id
            ).scalar()
            max_time = accounts * software.max_use_minutes * 30  # 假设每月30天
            item['usage_rate'] = round(stat.total_time / max_time * 100, 1) if max_time > 0 else 0
        else:
            item['usage_rate'] = 0

        result.append(item)

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'period_type': period_type,
            'period_value': period_value,
            'list': result
        }
    })


@stats_bp.route('/daily', methods=['GET'])
def get_daily():
    """获取日报表"""
    date = request.args.get('date', datetime.utcnow().strftime('%Y-%m-%d'))

    # 当日使用次数
    applications = Application.query.filter(
        Application.status == 2,
        func.date(Application.start_time) == date
    ).all()

    use_count = len(applications)
    total_time = sum(app.duration for app in applications)

    # 按软件分组
    software_stats = {}
    for app in applications:
        if app.software_id not in software_stats:
            software_stats[app.software_id] = {'count': 0, 'time': 0}
        software_stats[app.software_id]['count'] += 1
        software_stats[app.software_id]['time'] += app.duration

    software_list = []
    for sw_id, stats in software_stats.items():
        software = Software.query.get(sw_id)
        software_list.append({
            'software_id': sw_id,
            'software_name': software.name if software else '未知',
            'use_count': stats['count'],
            'total_time': stats['time']
        })

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'date': date,
            'use_count': use_count,
            'total_time': total_time,
            'software_list': sorted(software_list, key=lambda x: x['use_count'], reverse=True)
        }
    })
