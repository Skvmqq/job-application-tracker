"""Flask application factory and global error handlers."""

import os
from dotenv import load_dotenv
from flask import Flask, jsonify
from werkzeug.exceptions import BadRequest, MethodNotAllowed, RequestEntityTooLarge

from app.config import CONFIG_MAP
from app.exceptions import NotFoundError, ValidationError
from app.extensions import cors, db, migrate


def create_app(config_name: str | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    load_dotenv()

    app = Flask(__name__)

    env_name = config_name or os.getenv("FLASK_ENV", "development")
    config_class = CONFIG_MAP.get(env_name, CONFIG_MAP["development"])
    app.config.from_object(config_class)

    if env_name == "production":
        if not app.config.get("SQLALCHEMY_DATABASE_URI"):
            raise RuntimeError("DATABASE_URL must be set in production.")
        secret = app.config.get("SECRET_KEY")
        if not secret or secret == "dev-secret-key":
            raise RuntimeError("A secure SECRET_KEY must be set in production.")

    cors.init_app(
        app,
        resources={r"/api/*": {"origins": app.config.get("CORS_ORIGINS", [])}},
    )
    db.init_app(app)
    migrate.init_app(app, db)

    # Import models so SQLAlchemy and Flask-Migrate register table metadata.
    from app import models  # noqa: F401
    from app.routes.analytics import analytics_bp
    from app.routes.applications import applications_bp
    from app.routes.health import health_bp

    app.register_blueprint(health_bp, url_prefix="/api/v1")
    app.register_blueprint(applications_bp, url_prefix="/api/v1")
    app.register_blueprint(analytics_bp, url_prefix="/api/v1")
    _register_root_route(app)
    _register_security_headers(app)
    _register_error_handlers(app)

    return app


def _register_root_route(app: Flask) -> None:
    """Provide a helpful JSON response when visiting the backend root URL."""

    @app.get("/")
    def index():
        return jsonify(
            {
                "service": "Job Application Tracker API",
                "status": "running",
                "health": "/api/v1/health",
                "frontend_dev_url": "http://localhost:5173",
            }
        ), 200


def _register_security_headers(app: Flask) -> None:
    """Attach standard HTTP security headers to API responses."""

    @app.after_request
    def apply_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault(
            "Referrer-Policy", "strict-origin-when-cross-origin"
        )
        response.headers.setdefault("Cache-Control", "no-store")
        return response


def _register_error_handlers(app: Flask) -> None:
    """Register consistent JSON error responses without exposing tracebacks."""

    @app.errorhandler(ValidationError)
    def handle_validation_error(error: ValidationError):
        payload = {"error": error.message}
        if error.details:
            payload["details"] = error.details
        return jsonify(payload), 400

    @app.errorhandler(NotFoundError)
    def handle_domain_not_found(error: NotFoundError):
        return jsonify({"error": error.message}), 404

    @app.errorhandler(BadRequest)
    def handle_bad_request(_error):
        return jsonify({"error": "Invalid JSON request body."}), 400

    @app.errorhandler(404)
    def handle_not_found(_error):
        return jsonify({"error": "Resource not found."}), 404

    @app.errorhandler(MethodNotAllowed)
    def handle_method_not_allowed(_error):
        return jsonify({"error": "Method not allowed."}), 405

    @app.errorhandler(RequestEntityTooLarge)
    def handle_payload_too_large(_error):
        return jsonify({"error": "Request payload is too large."}), 413

    @app.errorhandler(500)
    def handle_internal_error(_error):
        return jsonify({"error": "Internal server error."}), 500
