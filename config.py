"""
ALPHA ENT SARL - Configuration
"""
import os
from datetime import timedelta


class BaseConfig:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'alpha-ent-secret-key-change-in-prod-2024')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'jwt-alpha-ent-secret-2024')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)

    # Mail
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', '')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', '')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', 'noreply@alphaent.cm')

    # Upload
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload

    # Session
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

    # Pagination
    ITEMS_PER_PAGE = 25

    # Entreprise
    COMPANY_NAME = 'ALPHA ENT SARL'
    COMPANY_EMAIL = 'contact@alphaent.cm'
    COMPANY_PHONE = '+237 XXX XXX XXX'
    COMPANY_ADDRESS = 'Cameroun'
    COMPANY_WEBSITE = 'https://alphaent.cm'

    # SMS (intégration Orange/MTN Cameroun)
    SMS_API_KEY = os.environ.get('SMS_API_KEY', '')
    SMS_SENDER = os.environ.get('SMS_SENDER', 'ALPHAENT')

    # Devise
    CURRENCY = 'FCFA'
    CURRENCY_SYMBOL = 'F'

    # TVA Cameroun
    TVA_RATE = 19.25
    AIR_RATE = 2.0


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DEV_DATABASE_URL',
        'postgresql://postgres:password@localhost/alpha_ent_dev'
    )
    SESSION_COOKIE_SECURE = False


class ProductionConfig(BaseConfig):
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'postgresql://alpha_ent_user:password@localhost/alpha_ent_prod'
    )
    # Sur PythonAnywhere, utiliser le format:
    # postgresql://username:password@username.postgres.pythonanywhere-services.com/username$dbname


class TestingConfig(BaseConfig):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    SESSION_COOKIE_SECURE = False


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': ProductionConfig
}
