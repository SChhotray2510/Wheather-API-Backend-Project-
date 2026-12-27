"""Application configuration loaded from environment variables."""

from dataclasses import dataclass
import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIR = PROJECT_ROOT / "frontend"

# Load project-level .env if present (never overrides already-set env vars)
load_dotenv(PROJECT_ROOT / ".env")


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Config:
    OPENWEATHER_API_KEY: str = os.getenv("OPENWEATHER_API_KEY", "").strip()
    OPENWEATHER_BASE_URL: str = os.getenv(
        "OPENWEATHER_BASE_URL", "https://api.openweathermap.org"
    ).rstrip("/")
    OPENWEATHER_TILE_BASE_URL: str = os.getenv(
        "OPENWEATHER_TILE_BASE_URL", "https://tile.openweathermap.org"
    ).rstrip("/")
    OPENWEATHER_TIMEOUT_SECONDS: float = float(
        os.getenv("OPENWEATHER_TIMEOUT_SECONDS", "10")
    )
    CACHE_MAX_ENTRIES: int = int(os.getenv("CACHE_MAX_ENTRIES", "256"))

    # Per-endpoint cache TTLs (seconds)
    TTL_CURRENT_WEATHER: int = 120
    TTL_FORECAST: int = 600
    TTL_ONECALL: int = 300
    TTL_AIR_CURRENT: int = 300
    TTL_AIR_HISTORY: int = 3600
    TTL_GEOCODING: int = 86400
    TTL_MAP_TILE: int = 600

    # Server settings
    FLASK_HOST: str = os.getenv("FLASK_HOST", "127.0.0.1")
    FLASK_PORT: int = int(os.getenv("FLASK_PORT", "5000"))
    FLASK_DEBUG: bool = _as_bool(os.getenv("FLASK_DEBUG"), default=False)
    FRONTEND_FOLDER: str = str(FRONTEND_DIR)
