"""Centralized HTTP client for OpenWeatherMap JSON and tile APIs."""

import json
from typing import Any
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from app.services.cache import TTLCache
from app.utils.errors import APIError


class OpenWeatherClient:
    """Wraps requests.Session with retries, timeouts, TTL cache, and error mapping."""

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        tile_base_url: str,
        timeout: float,
        cache: TTLCache,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.tile_base_url = tile_base_url.rstrip("/")
        self.timeout = timeout
        self.cache = cache

        retry_strategy = Retry(
            total=2,
            backoff_factor=0.3,
            status_forcelist=[502, 503, 504],
            allowed_methods=["GET"],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session = requests.Session()
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    def _require_key(self) -> None:
        if not self.api_key:
            raise APIError(
                "OPENWEATHER_API_KEY is not configured on the server.",
                status_code=500,
                code="MISSING_API_KEY",
            )

    @staticmethod
    def _build_cache_key(prefix: str, path: str, params: dict[str, Any]) -> str:
        serialized = json.dumps(params, sort_keys=True, separators=(",", ":"))
        return f"{prefix}:{path}:{serialized}"

    @staticmethod
    def _raise_for_upstream_status(
        status_code: int,
        message: str | None = None,
        *,
        is_onecall: bool = False,
    ) -> None:
        if status_code in (401, 403):
            if is_onecall:
                detail = (
                    "One Call API 3.0 requires a separate 'One Call by Call' "
                    "subscription enabled on your OpenWeatherMap account."
                )
            else:
                detail = message or "Upstream authentication failed. Check OPENWEATHER_API_KEY."
            raise APIError(
                detail,
                status_code=status_code,
                code="UPSTREAM_AUTH_ERROR",
                upstream_status=status_code,
            )
        if status_code == 404:
            raise APIError(
                message or "Location not found by OpenWeatherMap.",
                status_code=404,
                code="LOCATION_NOT_FOUND",
                upstream_status=404,
            )
        if status_code == 429:
            raise APIError(
                "OpenWeatherMap rate limit exceeded. Please wait and retry.",
                status_code=429,
                code="RATE_LIMITED",
                upstream_status=429,
            )
        if status_code == 400:
            raise APIError(
                message or "OpenWeatherMap rejected the request parameters.",
                status_code=400,
                code="INVALID_PARAMETER",
                upstream_status=400,
            )
        raise APIError(
            "OpenWeatherMap returned an unexpected error.",
            status_code=502,
            code="UPSTREAM_ERROR",
            upstream_status=status_code,
        )

    def get_json(
        self,
        path: str,
        params: dict[str, Any],
        *,
        ttl_seconds: int,
        is_onecall: bool = False,
    ) -> tuple[Any, bool]:
        """Fetch JSON from api.openweathermap.org. Returns (data, cache_hit)."""
        self._require_key()
        clean_params = {k: v for k, v in params.items() if v is not None}
        cache_key = self._build_cache_key("json", path, clean_params)

        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached, True

        url = f"{self.base_url}{path}"
        query = {**clean_params, "appid": self.api_key}

        try:
            response = self.session.get(url, params=query, timeout=self.timeout)
        except requests.Timeout as exc:
            raise APIError(
                "Request to OpenWeatherMap timed out.",
                status_code=504,
                code="UPSTREAM_TIMEOUT",
            ) from exc
        except requests.RequestException as exc:
            raise APIError(
                "Failed to connect to OpenWeatherMap.",
                status_code=502,
                code="UPSTREAM_ERROR",
            ) from exc

        if not response.ok:
            upstream_msg = None
            try:
                err_body = response.json()
                if isinstance(err_body, dict):
                    upstream_msg = err_body.get("message")
            except ValueError:
                upstream_msg = None
            self._raise_for_upstream_status(
                response.status_code,
                upstream_msg,
                is_onecall=is_onecall,
            )

        try:
            data = response.json()
        except ValueError as exc:
            raise APIError(
                "Received invalid JSON from OpenWeatherMap.",
                status_code=502,
                code="UPSTREAM_ERROR",
                upstream_status=response.status_code,
            ) from exc

        self.cache.set(cache_key, data, ttl_seconds)
        return data, False

    def get_tile(
        self,
        layer: str,
        z: int,
        x: int,
        y: int,
        *,
        ttl_seconds: int,
    ) -> tuple[bytes, bool]:
        """Fetch binary PNG weather tile from tile.openweathermap.org."""
        self._require_key()
        path = f"/map/{layer}/{z}/{x}/{y}.png"
        cache_key = f"tile:{path}"

        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached, True

        url = f"{self.tile_base_url}{path}"
        try:
            response = self.session.get(
                url,
                params={"appid": self.api_key},
                timeout=self.timeout,
            )
        except requests.Timeout as exc:
            raise APIError(
                "Tile request to OpenWeatherMap timed out.",
                status_code=504,
                code="UPSTREAM_TIMEOUT",
            ) from exc
        except requests.RequestException as exc:
            raise APIError(
                "Failed to fetch weather tile from OpenWeatherMap.",
                status_code=502,
                code="UPSTREAM_ERROR",
            ) from exc

        if not response.ok:
            self._raise_for_upstream_status(response.status_code)

        content = response.content
        self.cache.set(cache_key, content, ttl_seconds)
        return content, False
