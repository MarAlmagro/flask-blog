"""Flask application factory module.

Creates and configures the Flask application instance.
"""

from flask import Flask

from app.config import Config
from app.extensions import csrf, db, login_manager, oauth


def create_app(config_class=Config):
    """Create and configure Flask application instance.

    Args:
        config_class: Configuration class to use (default: Config)

    Returns:
        Flask: Configured Flask application instance
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    oauth.init_app(app)
    csrf.init_app(app)

    # Configure Flask-Login
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'

    @login_manager.user_loader
    def load_user(user_id):
        """Load user by ID for Flask-Login.

        Args:
            user_id: User ID as string

        Returns:
            User: User object or None if not found
        """
        from app.models import User
        return User.query.get(int(user_id))

    # Configure OAuth
    if app.config.get('GOOGLE_CLIENT_ID') and app.config.get('GOOGLE_CLIENT_SECRET'):
        oauth.register(
            name='google',
            client_id=app.config['GOOGLE_CLIENT_ID'],
            client_secret=app.config['GOOGLE_CLIENT_SECRET'],
            server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
            client_kwargs={
                'scope': 'openid email profile'
            }
        )

    # Register blueprints
    from app.auth import auth_bp
    from app.posts import posts_bp
    from app.ai import ai_bp
    from app.main import main_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(posts_bp, url_prefix='/posts')
    app.register_blueprint(ai_bp, url_prefix='/ai')
    app.register_blueprint(main_bp)

    # Exempt AI blueprint from CSRF (JSON API with session auth)
    csrf.exempt(ai_bp)

    # Create database tables
    with app.app_context():
        db.create_all()

    return app

