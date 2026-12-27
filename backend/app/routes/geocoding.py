"""Endpoint 5: Geocoding (Direct & Reverse)."""

from flask import Blueprint, current_app, jsonify, make_response, request

from app.utils.errors import APIError
from app.utils.validators import parse_int, validate_coordinates

geocoding_bp = Blueprint("geocoding", __name__)


def _geo_response(data, cache_hit: bool, ttl: int):
    resp = make_response(jsonify(data), 200)
    resp.headers["X-Cache"] = "HIT" if cache_hit else "MISS"
    resp.headers["Cache-Control"] = f"public, max-age={ttl}"
    return resp


@geocoding_bp.get("/direct")
def geocode_direct():
    """GET /geo/1.0/direct — city name to coordinates."""
    q = (request.args.get("q") or "").strip()
    if not q:
        raise APIError(
            "Missing required parameter 'q'.",
            status_code=400,
            code="INVALID_PARAMETER",
        )
    limit = parse_int(request.args.get("limit"), "limit", default=5, min_value=1, max_value=5)

    client = current_app.extensions["openweather_client"]
    ttl = current_app.config["TTL_GEOCODING"]
    data, cache_hit = client.get_json(
        "/geo/1.0/direct",
        {"q": q, "limit": limit},
        ttl_seconds=ttl,
    )
    return _geo_response(data, cache_hit, ttl)


@geocoding_bp.get("/reverse")
def geocode_reverse():
    """GET /geo/1.0/reverse — coordinates to place names."""
    lat, lon = validate_coordinates(request.args.get("lat"), request.args.get("lon"))
    limit = parse_int(request.args.get("limit"), "limit", default=5, min_value=1, max_value=5)

    client = current_app.extensions["openweather_client"]
    ttl = current_app.config["TTL_GEOCODING"]
    data, cache_hit = client.get_json(
        "/geo/1.0/reverse",
        {"lat": lat, "lon": lon, "limit": limit},
        ttl_seconds=ttl,
    )
    return _geo_response(data, cache_hit, ttl)
