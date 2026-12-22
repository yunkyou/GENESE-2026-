# Creates the Flask app and connects the database, security and routes
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect, CSRFError, generate_csrf
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# Shared objects, connected to the app in create_app
db = SQLAlchemy()
csrf = CSRFProtect()
# No global limit: one polling terminal serves many voters. Only logins are limited.


def client_ip():
    # Netlify passes the visitor's real address in this header
    return request.headers.get("x-nf-client-connection-ip") or get_remote_address()


limiter = Limiter(key_func=client_ip, storage_uri="memory://")


# App factory, so tests can build the app with their own settings
def create_app(config_class=None):
    app = Flask(__name__)
    if config_class is None:
        from config import Config as config_class
    app.config.from_object(config_class)

    if app.config.get("SESSION_COOKIE_SECURE"):  # behind Render's proxy: see the real client IP
        from werkzeug.middleware.proxy_fix import ProxyFix
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)

    # Database, CSRF protection and rate limiting
    db.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)

    # Register the tables and route groups
    from app import models  # noqa: F401  (registers the tables)
    from app.routes import voter, analyst, pages
    app.register_blueprint(voter.bp)
    app.register_blueprint(analyst.bp)
    app.register_blueprint(pages.bp)

    # Quick check that the server is running
    # API answers must never be cached by Netlify or the browser
    @app.after_request
    def no_cache(response):
        if request.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/api/health")
    def health():
        return jsonify(status="success", message="Genese E-Voting API is running")

    # Every POST must send this token, which blocks forged requests
    @app.get("/api/csrf")
    def csrf_token():
        return jsonify(csrf_token=generate_csrf())

    # Return all errors as JSON
    def error(message, code):
        return jsonify(status="error", message=message), code

    app.register_error_handler(CSRFError, lambda e: error("Security token missing or expired. Refresh the page.", 400))
    app.register_error_handler(404, lambda e: error("Not found.", 404))
    app.register_error_handler(429, lambda e: error("Too many attempts. Wait a minute and try again.", 429))

    return app
