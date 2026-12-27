"""Blueprint registration for all API routes."""

from flask import Flask

from app.routes.air_pollution import air_pollution_bp
from app.routes.geocoding import geocoding_bp
from app.routes.health import health_bp
from app.routes.maps import maps_bp
from app.routes.weather import weather_bp


def register_blueprints(app: Flask) -> None:
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(weather_bp, url_prefix="/api/weather")
    app.register_blueprint(air_pollution_bp, url_prefix="/api")
    app.register_blueprint(geocoding_bp, url_prefix="/api/geo")
    app.register_blueprint(maps_bp, url_prefix="/api/maps")
