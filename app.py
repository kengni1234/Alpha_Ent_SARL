"""
ALPHA ENT SARL - Application Factory Flask
"""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_mail import Mail
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_login import LoginManager
import logging
from logging.handlers import RotatingFileHandler
import os

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
mail = Mail()
login_manager = LoginManager()
limiter = Limiter(key_func=get_remote_address)


def create_app(config_name=None):
    app = Flask(__name__)

    # Configuration
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'production')

    from config import config
    app.config.from_object(config[config_name])

    # Initialiser les extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    mail.init_app(app)
    login_manager.init_app(app)
    limiter.init_app(app)

    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Veuillez vous connecter pour accéder à cette page.'
    login_manager.login_message_category = 'warning'

    # Enregistrer les blueprints
    _register_blueprints(app)

    # Enregistrer les gestionnaires d'erreurs
    _register_error_handlers(app)

    # Configurer le logging
    _configure_logging(app)

    # Créer les tables si nécessaire
    with app.app_context():
        db.create_all()
        _seed_initial_data()

    return app


def _register_blueprints(app):
    from routes.public import public_bp
    from routes.auth_routes import auth_bp
    from routes.admin_routes import admin_bp
    from routes.client_routes import client_bp
    from routes.crm_routes import crm_bp
    from routes.billing_routes import billing_bp
    from routes.recovery_routes import recovery_bp
    from routes.intervention_routes import intervention_bp
    from routes.report_routes import report_bp
    from routes.hr_routes import hr_bp
    from routes.ftth_routes import ftth_bp
    from routes.shop_routes import shop_bp
    from routes.api_routes import api_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(client_bp, url_prefix='/client')
    app.register_blueprint(crm_bp, url_prefix='/crm')
    app.register_blueprint(billing_bp, url_prefix='/billing')
    app.register_blueprint(recovery_bp, url_prefix='/recovery')
    app.register_blueprint(intervention_bp, url_prefix='/interventions')
    app.register_blueprint(report_bp, url_prefix='/reports')
    app.register_blueprint(hr_bp, url_prefix='/hr')
    app.register_blueprint(ftth_bp, url_prefix='/ftth')
    app.register_blueprint(shop_bp, url_prefix='/shop')
    app.register_blueprint(api_bp, url_prefix='/api/v1')


def _register_error_handlers(app):
    from flask import render_template

    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template('errors/500.html'), 500


def _configure_logging(app):
    if not app.debug:
        if not os.path.exists('logs'):
            os.mkdir('logs')
        file_handler = RotatingFileHandler(
            'logs/alpha_ent.log', maxBytes=10240, backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
        app.logger.setLevel(logging.INFO)
        app.logger.info('ALPHA ENT SARL - Démarrage')


def _seed_initial_data():
    """Créer les données initiales si nécessaire"""
    try:
        from models.user import User, Role
        if not Role.query.first():
            roles = [
                Role(name='super_admin', label='Super Administrateur'),
                Role(name='admin', label='Administrateur'),
                Role(name='technicien', label='Technicien'),
                Role(name='commercial', label='Commercial'),
                Role(name='recouvrement', label='Agent de Recouvrement'),
                Role(name='comptable', label='Comptable'),
                Role(name='client', label='Client'),
            ]
            from app import db
            db.session.add_all(roles)
            db.session.commit()

        if not User.query.filter_by(username='superadmin').first():
            from app import db
            super_admin_role = Role.query.filter_by(name='super_admin').first()
            admin = User(
                username='superadmin',
                email='admin@alphaent.cm',
                full_name='Super Administrateur',
                role=super_admin_role,
                is_active=True,
                is_2fa_enabled=False
            )
            admin.set_password('AlphaEnt@2024!')
            db.session.add(admin)
            db.session.commit()
    except Exception:
        pass
