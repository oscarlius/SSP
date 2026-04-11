"""
飞书 OAuth2.0 认证模块
流程：前端发起 → 飞书授权 → 回调获取 code → 换取用户信息 → 同步用户 → 签发 JWT
"""
import os
import secrets
import requests
from datetime import datetime
from flask import Blueprint, request, jsonify, redirect, current_app
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity,
    get_jwt
)
from models import db, User

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

# ── 飞书 API 常量 ────────────────────────────────────────────────
FEISHU_AUTHORIZE_URL = "https://open.feishu.cn/open-apis/authen/v1/index"
FEISHU_TOKEN_URL = "https://open.feishu.cn/open-apis/authen/v1/oidc/access_token"
FEISHU_USER_INFO_URL = "https://open.feishu.cn/open-apis/authen/v1/user_info"
FEISHU_APP_TOKEN_URL = "https://open.feishu.cn/open-apis/auth/v3/app_access_token/internal"


def _feishu_credentials():
    app_id = (os.environ.get("FEISHU_APP_ID") or "").strip()
    app_secret = (os.environ.get("FEISHU_APP_SECRET") or "").strip()
    return app_id, app_secret


def get_app_access_token():
    """获取飞书应用 access token（服务端调用用）"""
    app_id, app_secret = _feishu_credentials()
    if not app_id or not app_secret:
        raise Exception("飞书未配置：请设置环境变量 FEISHU_APP_ID、FEISHU_APP_SECRET")
    resp = requests.post(FEISHU_APP_TOKEN_URL, json={
        "app_id": app_id,
        "app_secret": app_secret,
    }, timeout=10)
    data = resp.json()
    if data.get("code") == 0:
        return data["app_access_token"]
    raise Exception(f"获取 app_access_token 失败: {data}")


def exchange_user_token(code: str) -> dict:
    """用授权码换取用户 access token（直接用 app_id/secret 换，无需 app_token）"""
    app_token = get_app_access_token()
    resp = requests.post(
        FEISHU_TOKEN_URL,
        headers={
            "Authorization": f"Bearer {app_token}",
            "Content-Type": "application/json"
        },
        json={
            "grant_type": "authorization_code",
            "code": code,
        },
        timeout=10
    )
    data = resp.json()
    if data.get("code") != 0:
        raise Exception(f"换取用户token失败: {data.get('msg', data)}")
    return data["data"]


def get_feishu_user_info(user_access_token: str) -> dict:
    """用用户 token 获取用户信息"""
    resp = requests.get(
        FEISHU_USER_INFO_URL,
        headers={"Authorization": f"Bearer {user_access_token}"},
        timeout=10
    )
    data = resp.json()
    if data.get("code") != 0:
        raise Exception(f"获取用户信息失败: {data.get('msg', data)}")
    return data["data"]


def sync_user(feishu_info: dict) -> User:
    """
    同步飞书用户到本地数据库。
    首次登录→创建；再次登录→更新最新信息。
    """
    open_id = feishu_info.get("open_id")
    union_id = feishu_info.get("union_id")

    user = User.query.filter_by(feishu_open_id=open_id).first()

    if not user:
        # 新用户：自动创建
        user = User(
            name=feishu_info.get("name", "未知用户"),
            avatar_url=feishu_info.get("avatar_url") or feishu_info.get("avatar", {}).get("avatar_240", ""),
            department=feishu_info.get("department", ""),
            phone=feishu_info.get("mobile", ""),
            email=feishu_info.get("email", feishu_info.get("enterprise_email", "")),
            feishu_open_id=open_id,
            feishu_union_id=union_id,
            role=0,  # 默认普通用户
        )
        db.session.add(user)
        current_app.logger.info(f"新用户首次登录，已创建：{user.name} ({open_id})")
    else:
        # 老用户：更新可能变化的信息
        user.name = feishu_info.get("name", user.name)
        user.avatar_url = feishu_info.get("avatar_url") or feishu_info.get("avatar", {}).get("avatar_240", user.avatar_url)
        user.department = feishu_info.get("department", user.department)
        user.phone = feishu_info.get("mobile", user.phone)
        user.email = feishu_info.get("email", feishu_info.get("enterprise_email", user.email))
        user.feishu_union_id = union_id
        current_app.logger.info(f"用户登录，已更新信息：{user.name} ({open_id})")

    user.last_login_at = datetime.utcnow()
    db.session.commit()
    return user


# ── 路由 ──────────────────────────────────────────────────────────

@auth_bp.route('/feishu/login', methods=['GET'])
def feishu_login():
    """
    返回飞书授权跳转 URL。
    前端调用后直接 window.location.href 跳转。
    """
    app_id, _ = _feishu_credentials()
    redirect_uri = (os.environ.get("FEISHU_REDIRECT_URI") or "").strip()
    if not app_id or not redirect_uri:
        current_app.logger.error("飞书 OAuth 缺少 FEISHU_APP_ID 或 FEISHU_REDIRECT_URI")
        return jsonify({
            "code": 1,
            "message": "飞书登录未配置：请配置 FEISHU_APP_ID 与 FEISHU_REDIRECT_URI（Docker 部署时需在 compose 中传入）",
        }), 503

    state = secrets.token_urlsafe(16)  # CSRF 防护

    import urllib.parse
    params = urllib.parse.urlencode({
        "app_id": app_id,
        "redirect_uri": redirect_uri,
        "state": state,
    })
    auth_url = f"{FEISHU_AUTHORIZE_URL}?{params}"

    current_app.logger.info(f"Generated Feishu Auth URL: {auth_url}")
    current_app.logger.info(f"Using App ID: {app_id}")
    current_app.logger.info(f"Using Redirect URI: {redirect_uri}")

    return jsonify({
        "code": 0,
        "data": {"auth_url": auth_url}
    })


@auth_bp.route('/feishu/callback', methods=['GET'])
def feishu_callback():
    """
    飞书 OAuth 回调地址。
    收到 code → 换 token → 获取用户信息 → 同步用户 → 签发 JWT → 重定向前端
    """
    code = request.args.get("code")
    error = request.args.get("error")

    if error or not code:
        # 用户取消授权，重定向回登录页
        return redirect("/?auth_error=cancelled")

    try:
        # Step 1: 用 code 换 user access token
        token_data = exchange_user_token(code)
        user_access_token = token_data.get("access_token")

        # Step 2: 获取飞书用户信息
        feishu_info = get_feishu_user_info(user_access_token)

        # Step 3: 同步用户到本地数据库
        user = sync_user(feishu_info)

        # Step 4: 签发内部 JWT（8小时有效）
        jwt_token = create_access_token(
            identity=str(user.id),
            additional_claims={
                "name": user.name,
                "role": user.role,
                "avatar_url": user.avatar_url,
                "department": user.department,
            }
        )

        # Step 5: 重定向到前端，将 token 拼入 URL hash（不经过服务器日志）
        frontend_url = f"/?token={jwt_token}"
        return redirect(frontend_url)

    except Exception as e:
        current_app.logger.error(f"飞书登录失败: {e}")
        return redirect(f"/?auth_error={str(e)[:100]}")


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_me():
    """获取当前登录用户信息（需 JWT）"""
    user_id = get_jwt_identity()
    claims = get_jwt()

    user = User.query.get(int(user_id))
    if not user:
        return jsonify({"code": 1, "message": "用户不存在"}), 404

    return jsonify({
        "code": 0,
        "data": user.to_dict()
    })


@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """登出（前端清除 token 即可，此接口用于记录日志）"""
    user_id = get_jwt_identity()
    current_app.logger.info(f"用户 {user_id} 已登出")
    return jsonify({"code": 0, "message": "已登出"})
