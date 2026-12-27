"""Weather endpoints: Current Weather, 5-Day Forecast, and One Call 3.0."""

from flask import Blueprint, current_app, jsonify, make_response, request

from app.utils.validators import (
    parse_int,
    validate_coordinates,
    validate_exclude,
    validate_location_params,
    validate_optional_lang,
    validate_units,
)

weather_bp = Blueprint("weather", __name__)


def _json_with_cache_header(data, cache_hit: bool, max_age: int):
    resp = make_response(jsonify(data), 200)
    resp.headers["X-Cache"] = "HIT" if cache_hit else "MISS"
    resp.headers["Cache-Control"] = f"public, max-age={max_age}"
    return resp


@weather_bp.get("/current")
def current_weather():
    """Endpoint 1: GET /data/2.5/weather."""
    params = validate_location_params(request.args)
    params["units"] = validate_units(request.args.get("units"))
    lang = validate_optional_lang(request.args.get("lang"))
    if lang:
        params["lang"] = lang

    client = current_app.extensions["openweather_client"]
    ttl = current_app.config["TTL_CURRENT_WEATHER"]
    data, cache_hit = client.get_json("/data/2.5/weather", params, ttl_seconds=ttl)
    return _json_with_cache_header(data, cache_hit, ttl)


@weather_bp.get("/forecast")
def forecast():
    """Endpoint 2: GET /data/2.5/forecast (5-day / 3-hour)."""
    params = validate_location_params(request.args)
    params["units"] = validate_units(request.args.get("units"))
    cnt = parse_int(request.args.get("cnt"), "cnt", min_value=1, max_value=40)
    if cnt is not None:
        params["cnt"] = cnt
    lang = validate_optional_lang(request.args.get("lang"))
    if lang:
        params["lang"] = lang

    client = current_app.extensions["openweather_client"]
    ttl = current_app.config["TTL_FORECAST"]
    data, cache_hit = client.get_json("/data/2.5/forecast", params, ttl_seconds=ttl)
    return _json_with_cache_header(data, cache_hit, ttl)


@weather_bp.get("/onecall")
def onecall():
    """Endpoint 3: GET /data/3.0/onecall (requires separate subscription)."""
    lat, lon = validate_coordinates(request.args.get("lat"), request.args.get("lon"))
    params: dict[str, str | float] = {
        "lat": lat,
        "lon": lon,
        "units": validate_units(request.args.get("units")),
    }
    exclude = validate_exclude(request.args.get("exclude"))
    if exclude:
        params["exclude"] = exclude
    lang = validate_optional_lang(request.args.get("lang"))
    if lang:
        params["lang"] = lang

    client = current_app.extensions["openweather_client"]
    ttl = current_app.config["TTL_ONECALL"]
    data, cache_hit = client.get_json(
        "/data/3.0/onecall",
        params,
        ttl_seconds=ttl,
        is_onecall=True,
    )
    return _json_with_cache_header(data, cache_hit, ttl)
