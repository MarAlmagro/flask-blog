"""Flask application factory module.

Creates and configures the Flask application instance.
"""

import logging
from logging.handlers import RotatingFileHandler

from flask import Flask, render_template, request
from dotenv import load_dotenv
from app.config import Config
from app.extensions import cors, csrf, db, login_manager, migrate, oauth, swagger
from app.models import User

# Register blueprints
from app.auth import auth_bp
from app.posts import posts_bp
from app.ai import ai_bp
from app.main import main_bp


load_dotenv()


def _configure_logging(app):
    """Configure application logging.

    Sets up rotating file handler for production environments
    and structured logging format.

    Args:
        app: Flask application instance
    """
    if not app.debug and not app.testing:
        # Create logs directory if it doesn't exist
        logs_dir = app.config.get("LOG_DIR")
        logs_dir.mkdir(exist_ok=True)

        # Configure rotating file handler
        file_handler = RotatingFileHandler(
            logs_dir / app.config.get("LOG_FILE"),
            maxBytes=app.config.get("LOG_MAX_BYTES"),
            backupCount=app.config.get("LOG_BACKUP_COUNT"),
        )
        file_handler.setFormatter(
            logging.Formatter(
                "%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]"
            )
        )
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)

        app.logger.setLevel(logging.INFO)
        app.logger.info("Flask-Blog startup")


def create_app(config_class=Config):
    """Create and configure Flask application instance.

    Args:
        config_class: Configuration class to use (default: Config)

    Returns:
        Flask: Configured Flask application instance
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Configure logging
    _configure_logging(app)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    oauth.init_app(app)
    csrf.init_app(app)
    cors.init_app(
        app,
        origins=app.config.get("CORS_ORIGINS"),
        supports_credentials=app.config.get("CORS_SUPPORTS_CREDENTIALS"),
        allow_headers=app.config.get("CORS_ALLOW_HEADERS"),
        methods=app.config.get("CORS_METHODS"),
    )
    swagger.init_app(app)

    # Configure OAuth
    if app.config.get("GOOGLE_CLIENT_ID") and app.config.get("GOOGLE_CLIENT_SECRET"):
        oauth.register(
            name="google",
            client_id=app.config["GOOGLE_CLIENT_ID"],
            client_secret=app.config["GOOGLE_CLIENT_SECRET"],
            server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
            client_kwargs={"scope": "openid email profile"},
        )

    # Configure Flask-Login
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."
    login_manager.login_message_category = "info"

    @login_manager.user_loader
    def load_user(user_id):
        """Load user by ID for Flask-Login.

        Args:
            user_id: User ID as string

        Returns:
            User: User object or None if not found
        """

        return db.session.get(User, int(user_id))

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(posts_bp, url_prefix="/posts")
    app.register_blueprint(ai_bp, url_prefix="/ai")
    app.register_blueprint(main_bp)

    # Exempt AI blueprint from CSRF (JSON API with session auth)
    csrf.exempt(ai_bp)

    # Register request/response logging
    @app.before_request
    def log_request_info():
        """Log incoming request details."""
        if not app.debug:
            app.logger.info(
                "Request: %s %s | IP: %s | User-Agent: %s",
                request.method,
                request.path,
                request.remote_addr,
                request.headers.get("User-Agent", "Unknown"),
            )

    @app.after_request
    def log_response_info(response):
        """Log response status.

        Args:
            response: Flask response object

        Returns:
            Flask response object
        """
        if not app.debug:
            app.logger.info(
                "Response: %s %s | Status: %s",
                request.method,
                request.path,
                response.status_code,
            )
        return response

    # Register error handlers
    @app.errorhandler(400)
    def bad_request_error(error):
        """Handle 400 Bad Request errors.

        Args:
            error: The error object

        Returns:
            tuple: Rendered template and status code
        """
        app.logger.warning("Bad request: %s", request.url)
        return render_template("errors/400.html"), 400

    @app.errorhandler(403)
    def forbidden_error(error):
        """Handle 403 Forbidden errors.

        Args:
            error: The error object

        Returns:
            tuple: Rendered template and status code
        """
        app.logger.warning("Forbidden access attempt: %s", request.url)
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found_error(error):
        """Handle 404 Not Found errors.

        Args:
            error: The error object

        Returns:
            tuple: Rendered template and status code
        """
        app.logger.info("Page not found: %s", request.url)
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 Internal Server errors.

        Args:
            error: The error object

        Returns:
            tuple: Rendered template and status code
        """
        db.session.rollback()
        app.logger.error("Internal server error: %s", str(error), exc_info=True)
        return render_template("errors/500.html"), 500

    @app.errorhandler(Exception)
    def handle_exception(error):
        """Handle all unhandled exceptions.

        Args:
            error: The exception object

        Returns:
            tuple: Rendered template and status code
        """
        db.session.rollback()
        app.logger.error("Unhandled exception: %s", str(error), exc_info=True)
        return render_template("errors/500.html"), 500

    # Create database tables (commented out - use Flask-Migrate instead)
    # with app.app_context():
    #     db.create_all()

    return app
