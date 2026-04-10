"""
Routes package
"""
from .software import software_bp
from .application import application_bp
from .otp import otp_bp
from .stats import stats_bp
from .admin import admin_bp

__all__ = [
    'software_bp',
    'application_bp',
    'otp_bp',
    'stats_bp',
    'admin_bp'
]
