"""
申请相关API
"""
from flask import Blueprint, request, jsonify
from models import db, User, Software, Account, Application, OtpCode, UserStatistics
from datetime import datetime, timedelta
from sqlalchemy import func

application_bp = Blueprint('application', __name__, url_prefix='/api/application')


def get_or_create_user(user_id=1):
    """获取或创建默认用户（第一阶段模拟登录）"""
    user = User.query.get(user_id)
    if not user:
        user = User(id=user_id, name='测试用户', department='测试部门')
        db.session.add(user)
        db.session.commit()
    return user


def update_user_statistics(user_id, software_id, duration):
    """更新用户统计"""
    month = datetime.utcnow().strftime('%Y-%m')

    # 更新月统计
    stat = UserStatistics.query.filter_by(
        user_id=user_id,
        software_id=software_id,
        period_type=3,
        period_value=month
    ).first()

    if not stat:
        stat = UserStatistics(
            user_id=user_id,
            software_id=software_id,
            period_type=3,
            period_value=month
        )
        db.session.add(stat)

    stat.use_count += 1
    stat.total_time += duration
    stat.updated_at = datetime.utcnow()

    # 更新总计
    total_stat = UserStatistics.query.filter_by(
        user_id=user_id,
        software_id=None,
        period_type=0,
        period_value=''
    ).first()

    if not total_stat:
        total_stat = UserStatistics(
            user_id=user_id,
            software_id=None,
            period_type=0,
            period_value=''
        )
        db.session.add(total_stat)

    total_stat.use_count += 1
    total_stat.total_time += duration
    total_stat.updated_at = datetime.utcnow()

    db.session.commit()


@application_bp.route('/apply', methods=['POST'])
def apply():
    """提交使用申请"""
    data = request.get_json()
    software_id = data.get('software_id')
    reason = data.get('reason', '')
    user_id = data.get('user_id', 1)  # 第一阶段使用默认用户

    # 验证软件存在
    software = Software.query.get(software_id)
    if not software or software.status != 1:
        return jsonify({'code': 1, 'message': '软件不存在或已禁用'})

    user = get_or_create_user(user_id)

    # 检查用户是否已有进行中的申请
    existing = Application.query.filter(
        Application.user_id == user_id,
        Application.status.in_([0, 1])
    ).first()

    if existing:
        return jsonify({
            'code': 2,
            'message': '您已有进行中的申请',
            'data': existing.to_dict()
        })

    # 查找空闲账号
    free_account = Account.query.filter_by(
        software_id=software_id,
        status=0
    ).order_by(Account.priority.desc()).first()

    if free_account:
        # 有空闲账号，直接分配
        free_account.status = 1
        free_account.current_user_id = user_id
        free_account.expire_time = datetime.utcnow() + timedelta(minutes=software.max_use_minutes)

        application = Application(
            user_id=user_id,
            account_id=free_account.id,
            software_id=software_id,
            status=1,  # 使用中
            reason=reason,
            allocated_at=datetime.utcnow(),
            start_time=datetime.utcnow()
        )
        db.session.add(application)
        db.session.commit()

        return jsonify({
            'code': 0,
            'message': '分配成功',
            'data': {
                'status': 'allocated',
                'application': application.to_dict(),
                'account': free_account.to_dict(show_phone=True)
            }
        })
    else:
        # 无空闲账号，加入队列
        queue_count = Application.query.filter_by(
            software_id=software_id,
            status=0
        ).count()

        application = Application(
            user_id=user_id,
            software_id=software_id,
            status=0,  # 排队中
            queue_position=queue_count + 1,
            reason=reason
        )
        db.session.add(application)
        db.session.commit()

        return jsonify({
            'code': 0,
            'message': '已加入排队',
            'data': {
                'status': 'queued',
                'application': application.to_dict(),
                'queue_position': queue_count + 1
            }
        })


@application_bp.route('/my', methods=['GET'])
def get_my():
    """获取我的申请记录"""
    user_id = request.args.get('user_id', 1)
    status = request.args.get('status')  # 可选筛选状态

    query = Application.query.filter_by(user_id=user_id)

    if status is not None:
        query = query.filter_by(status=int(status))

    applications = query.order_by(Application.created_at.desc()).limit(20).all()

    # 为使用中的申请添加最新验证码
    result = []
    for app in applications:
        app_dict = app.to_dict()

        if app.status == 1 and app.account_id:
            # 获取最新验证码
            latest_otp = OtpCode.query.filter_by(
                account_id=app.account_id,
                status=0
            ).order_by(OtpCode.received_at.desc()).first()

            if latest_otp:
                app_dict['latest_otp'] = latest_otp.to_dict()

            # 计算剩余时间
            if app.account and app.account.expire_time:
                remaining = (app.account.expire_time - datetime.utcnow()).total_seconds()
                app_dict['remaining_seconds'] = max(0, int(remaining))

        result.append(app_dict)

    return jsonify({'code': 0, 'message': 'success', 'data': result})


@application_bp.route('/current', methods=['GET'])
def get_current():
    """获取当前使用中的申请"""
    user_id = request.args.get('user_id', 1)

    application = Application.query.filter_by(
        user_id=user_id,
        status=1
    ).first()

    if not application:
        return jsonify({'code': 0, 'message': '无使用中的申请', 'data': None})

    app_dict = application.to_dict()

    # 获取账号信息
    if application.account:
        app_dict['account'] = application.account.to_dict(show_phone=True)

        # 获取最新验证码
        latest_otp = OtpCode.query.filter_by(
            account_id=application.account_id,
            status=0
        ).order_by(OtpCode.received_at.desc()).first()

        if latest_otp:
            app_dict['latest_otp'] = latest_otp.to_dict()

        # 计算剩余时间
        if application.account.expire_time:
            remaining = (application.account.expire_time - datetime.utcnow()).total_seconds()
            app_dict['remaining_seconds'] = max(0, int(remaining))

    return jsonify({'code': 0, 'message': 'success', 'data': app_dict})


@application_bp.route('/cancel', methods=['POST'])
def cancel():
    """取消申请/释放账号"""
    data = request.get_json()
    application_id = data.get('application_id')
    user_id = data.get('user_id', 1)

    application = Application.query.get(application_id)
    if not application:
        return jsonify({'code': 1, 'message': '申请不存在'})

    if application.user_id != user_id:
        return jsonify({'code': 2, 'message': '无权操作'})

    if application.status == 0:
        # 排队中，直接取消
        application.status = 3  # 已取消
        db.session.commit()
        return jsonify({'code': 0, 'message': '已取消排队'})

    elif application.status == 1:
        # 使用中，释放账号
        account = application.account
        if account:
            # 计算使用时长
            if application.start_time:
                duration = int((datetime.utcnow() - application.start_time).total_seconds() / 60)
                application.duration = duration

                # 更新统计
                update_user_statistics(user_id, application.software_id, duration)

                # 更新账号统计
                account.total_use_count += 1
                account.total_use_time += duration

            # 释放账号
            account.status = 0
            account.current_user_id = None
            account.expire_time = None

        application.status = 2  # 已完成
        application.end_time = datetime.utcnow()
        db.session.commit()

        # 检查是否有排队的人
        next_in_queue = Application.query.filter_by(
            software_id=application.software_id,
            status=0
        ).order_by(Application.queue_position).first()

        if next_in_queue:
            # 分配给下一个人
            next_in_queue.status = 1
            next_in_queue.allocated_at = datetime.utcnow()
            next_in_queue.start_time = datetime.utcnow()

            if account:
                account.status = 1
                account.current_user_id = next_in_queue.user_id
                software = Software.query.get(application.software_id)
                if software:
                    account.expire_time = datetime.utcnow() + timedelta(minutes=software.max_use_minutes)

                next_in_queue.account_id = account.id

            db.session.commit()

        return jsonify({'code': 0, 'message': '已释放账号'})

    else:
        return jsonify({'code': 3, 'message': '当前状态无法操作'})


@application_bp.route('/queue/<int:software_id>', methods=['GET'])
def get_queue(software_id):
    """获取排队列表"""
    applications = Application.query.filter_by(
        software_id=software_id,
        status=0
    ).order_by(Application.queue_position).all()

    result = [app.to_dict() for app in applications]
    return jsonify({'code': 0, 'message': 'success', 'data': result})
