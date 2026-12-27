"""Flask app factory for Weather API Hub."""

from pathlib import Path
from flask import Flask, send_from_directory

from app.config import Config
from app.routes import register_blueprints
from app.services.cache import TTLCache
from app.services.openweather_client import OpenWeatherClient
from app.utils.errors import register_error_handlers


def create_app(test_config: dict | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    config_obj = Config()
    frontend_dir = Path(config_obj.FRONTEND_FOLDER)

    app = Flask(__name__, static_folder=None)
    app.config.from_object(config_obj)

    if test_config:
        app.config.update(test_config)

    # Shared services
    cache = TTLCache(max_entries=app.config["CACHE_MAX_ENTRIES"])
    ow_client = OpenWeatherClient(
        api_key=app.config["OPENWEATHER_API_KEY"],
        base_url=app.config["OPENWEATHER_BASE_URL"],
        tile_base_url=app.config["OPENWEATHER_TILE_BASE_URL"],
        timeout=app.config["OPENWEATHER_TIMEOUT_SECONDS"],
        cache=cache,
    )
    app.extensions["cache"] = cache
    app.extensions["openweather_client"] = ow_client

    # API blueprints & unified JSON errors
    register_error_handlers(app)
    register_blueprints(app)

    # Serve vanilla HTML/CSS/JS frontend from the same origin (no CORS needed)
    @app.get("/")
    def serve_index():
        return send_from_directory(frontend_dir, "index.html")

    @app.get("/<path:asset_path>")
    def serve_frontend_asset(asset_path: str):
        if asset_path.startswith("api/"):
            return {"error": {"code": "NOT_FOUND", "message": "API route not found."}}, 404
        target = (frontend_dir / asset_path).resolve()
        if frontend_dir.resolve() not in target.parents or not target.is_file():
            return send_from_directory(frontend_dir, "index.html")
        return send_from_directory(frontend_dir, asset_path)

    return app
