from dotenv import load_dotenv
from flask import Flask, request, make_response

from app.api.routes import api_bp
from app.config import Config
from app.db import init_db, initialize_catalog
from app.routes import ALL_BLUEPRINTS


def create_app() -> Flask:
    load_dotenv()

    app = Flask(__name__)
    app.config.from_object(Config)

    # ── Manual CORS – handles preflight and all real requests ──────────
    @app.before_request
    def handle_preflight():
        if request.method == "OPTIONS":
            res = make_response()
            res.headers["Access-Control-Allow-Origin"] = "*"
            res.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
            res.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
            res.headers["Access-Control-Max-Age"] = "3600"
            return res

    @app.after_request
    def add_cors_headers(response):
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization"
        return response
    # ──────────────────────────────────────────────────────────────────

    init_db(app)

    # Register the legacy api blueprint (backward compat with frontend)
    app.register_blueprint(api_bp)

    # Register all new modular route blueprints (spec-compliant standalone endpoints)
    for blueprint in ALL_BLUEPRINTS:
        app.register_blueprint(blueprint)

    with app.app_context():
        initialize_catalog()

    return app

