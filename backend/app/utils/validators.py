"""Strict query and path parameter validators."""

from app.utils.errors import APIError

ALLOWED_UNITS = {"metric", "imperial", "standard"}
ALLOWED_AIR_MODES = {"current", "forecast", "history"}
ALLOWED_ONECALL_EXCLUDES = {"current", "minutely", "hourly", "daily", "alerts"}
ALLOWED_MAP_LAYERS = {
    "clouds_new",
    "precipitation_new",
    "pressure_new",
    "wind_new",
    "temp_new",
}
MIN_ZOOM = 0
MAX_ZOOM = 19


def _parse_float(raw: str | None, name: str) -> float:
    if raw is None or raw.strip() == "":
        raise APIError(
            f"Missing required parameter '{name}'.",
            status_code=400,
            code="INVALID_PARAMETER",
        )
    try:
        return float(raw)
    except ValueError as exc:
        raise APIError(
            f"Parameter '{name}' must be a valid number.",
            status_code=400,
            code="INVALID_PARAMETER",
        ) from exc


def parse_int(
    raw: str | None,
    name: str,
    *,
    required: bool = False,
    default: int | None = None,
    min_value: int | None = None,
    max_value: int | None = None,
) -> int | None:
    if raw is None or raw.strip() == "":
        if required:
            raise APIError(
                f"Missing required parameter '{name}'.",
                status_code=400,
                code="INVALID_PARAMETER",
            )
        return default
    try:
        value = int(raw)
    except ValueError as exc:
        raise APIError(
            f"Parameter '{name}' must be an integer.",
            status_code=400,
            code="INVALID_PARAMETER",
        ) from exc
    if min_value is not None and value < min_value:
        raise APIError(
            f"Parameter '{name}' must be >= {min_value}.",
            status_code=400,
            code="INVALID_PARAMETER",
        )
    if max_value is not None and value > max_value:
        raise APIError(
            f"Parameter '{name}' must be <= {max_value}.",
            status_code=400,
            code="INVALID_PARAMETER",
        )
    return value


def validate_coordinates(lat_raw: str | None, lon_raw: str | None) -> tuple[float, float]:
    lat = _parse_float(lat_raw, "lat")
    lon = _parse_float(lon_raw, "lon")
    if not (-90.0 <= lat <= 90.0):
        raise APIError(
            "Parameter 'lat' must be between -90 and 90.",
            status_code=400,
            code="INVALID_PARAMETER",
        )
    if not (-180.0 <= lon <= 180.0):
        raise APIError(
            "Parameter 'lon' must be between -180 and 180.",
            status_code=400,
            code="INVALID_PARAMETER",
        )
    return lat, lon


def validate_units(raw: str | None) -> str:
    units = (raw or "metric").strip().lower()
    if units not in ALLOWED_UNITS:
        allowed = ", ".join(sorted(ALLOWED_UNITS))
        raise APIError(
            f"Parameter 'units' must be one of: {allowed}.",
            status_code=400,
            code="INVALID_PARAMETER",
        )
    return units


def validate_location_params(args) -> dict[str, str | float | int]:
    """Validate location selector: q, id, zip, or lat+lon."""
    q = (args.get("q") or "").strip()
    city_id = (args.get("id") or "").strip()
    zip_code = (args.get("zip") or "").strip()
    lat_raw = args.get("lat")
    lon_raw = args.get("lon")

    if q:
        return {"q": q}
    if city_id:
        parsed_id = parse_int(city_id, "id", required=True, min_value=1)
        return {"id": parsed_id}  # type: ignore[dict-item]
    if zip_code:
        return {"zip": zip_code}
    if lat_raw is not None or lon_raw is not None:
        lat, lon = validate_coordinates(lat_raw, lon_raw)
        return {"lat": lat, "lon": lon}

    raise APIError(
        "Provide one of: q (city name), id (city ID), zip, or both lat and lon.",
        status_code=400,
        code="INVALID_PARAMETER",
    )


def validate_optional_lang(raw: str | None) -> str | None:
    if not raw or not raw.strip():
        return None
    lang = raw.strip().lower()
    if len(lang) > 10 or not all(ch.isalpha() or ch == "_" for ch in lang):
        raise APIError(
            "Parameter 'lang' contains invalid characters.",
            status_code=400,
            code="INVALID_PARAMETER",
        )
    return lang


def validate_exclude(raw: str | None) -> str | None:
    if not raw or not raw.strip():
        return None
    items = [item.strip().lower() for item in raw.split(",") if item.strip()]
    invalid = [item for item in items if item not in ALLOWED_ONECALL_EXCLUDES]
    if invalid:
        allowed = ", ".join(sorted(ALLOWED_ONECALL_EXCLUDES))
        raise APIError(
            f"Invalid 'exclude' values: {', '.join(invalid)}. Allowed: {allowed}.",
            status_code=400,
            code="INVALID_PARAMETER",
        )
    # Deduplicate while preserving order
    return ",".join(dict.fromkeys(items))


def validate_air_mode(raw: str | None) -> str:
    mode = (raw or "current").strip().lower()
    if mode not in ALLOWED_AIR_MODES:
        allowed = ", ".join(sorted(ALLOWED_AIR_MODES))
        raise APIError(
            f"Parameter 'mode' must be one of: {allowed}.",
            status_code=400,
            code="INVALID_PARAMETER",
        )
    return mode


def validate_tile_params(layer: str, z: int, x: int, y: int) -> None:
    if layer not in ALLOWED_MAP_LAYERS:
        allowed = ", ".join(sorted(ALLOWED_MAP_LAYERS))
        raise APIError(
            f"Unsupported map layer '{layer}'. Allowed: {allowed}.",
            status_code=400,
            code="INVALID_PARAMETER",
        )
    if not (MIN_ZOOM <= z <= MAX_ZOOM):
        raise APIError(
            f"Tile zoom 'z' must be between {MIN_ZOOM} and {MAX_ZOOM}.",
            status_code=400,
            code="INVALID_PARAMETER",
        )
    max_coord = 1 << z
    if not (0 <= x < max_coord and 0 <= y < max_coord):
        raise APIError(
            f"For zoom z={z}, tile coordinates x and y must be between 0 and {max_coord - 1}.",
            status_code=400,
            code="INVALID_PARAMETER",
        )
