"""Health check endpoint."""

from flask import Blueprint, current_app, jsonify

health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health_check():
    client = current_app.extensions["openweather_client"]
    return jsonify(
        {
            "status": "ok",
            "api_key_configured": client.is_configured,
            "endpoints": [
                "/api/weather/current",
                "/api/weather/forecast",
                "/api/weather/onecall",
                "/api/air-pollution",
                "/api/geo/direct",
                "/api/geo/reverse",
                "/api/maps/{layer}/{z}/{x}/{y}.png",
            ],
        }
    )
