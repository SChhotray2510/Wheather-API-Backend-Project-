"""Endpoint 6: Weather Map tile proxy (PNG)."""

from flask import Blueprint, Response, current_app

from app.utils.validators import validate_tile_params

maps_bp = Blueprint("maps", __name__)


@maps_bp.get("/<layer>/<int:z>/<int:x>/<int:y>.png")
def map_tile(layer: str, z: int, x: int, y: int):
    """Proxy PNG tiles from tile.openweathermap.org without exposing the API key."""
    validate_tile_params(layer, z, x, y)

    client = current_app.extensions["openweather_client"]
    ttl = current_app.config["TTL_MAP_TILE"]
    tile_bytes, cache_hit = client.get_tile(layer, z, x, y, ttl_seconds=ttl)

    response = Response(tile_bytes, status=200, mimetype="image/png")
    response.headers["Cache-Control"] = f"public, max-age={ttl}"
    response.headers["X-Cache"] = "HIT" if cache_hit else "MISS"
    return response
