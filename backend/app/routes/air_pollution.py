"""Endpoint 4: Air Pollution (current, forecast, history)."""

from flask import Blueprint, current_app, jsonify, make_response, request

from app.utils.errors import APIError
from app.utils.validators import parse_int, validate_air_mode, validate_coordinates

air_pollution_bp = Blueprint("air_pollution", __name__)

MODE_PATHS = {
    "current": "/data/2.5/air_pollution",
    "forecast": "/data/2.5/air_pollution/forecast",
    "history": "/data/2.5/air_pollution/history",
}


@air_pollution_bp.get("/air-pollution")
def air_pollution():
    """Proxy current, forecast, or historical air quality data."""
    lat, lon = validate_coordinates(request.args.get("lat"), request.args.get("lon"))
    mode = validate_air_mode(request.args.get("mode"))

    params: dict[str, int | float] = {"lat": lat, "lon": lon}
    if mode == "history":
        start = parse_int(request.args.get("start"), "start", required=True, min_value=0)
        end = parse_int(request.args.get("end"), "end", required=True, min_value=1)
        assert start is not None and end is not None
        if start >= end:
            raise APIError(
                "Parameter 'start' must be less than 'end'.",
                status_code=400,
                code="INVALID_PARAMETER",
            )
        params["start"] = start
        params["end"] = end
        ttl = current_app.config["TTL_AIR_HISTORY"]
    else:
        ttl = current_app.config["TTL_AIR_CURRENT"]

    client = current_app.extensions["openweather_client"]
    data, cache_hit = client.get_json(MODE_PATHS[mode], params, ttl_seconds=ttl)

    resp = make_response(jsonify(data), 200)
    resp.headers["X-Cache"] = "HIT" if cache_hit else "MISS"
    resp.headers["Cache-Control"] = f"public, max-age={ttl}"
    return resp
