"""Shared pytest fixtures for Weather API Hub tests."""

from pathlib import Path
import sys
from unittest.mock import MagicMock
import pytest

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import create_app  # noqa: E402


def make_mock_response(*, status_code=200, json_data=None, content=b""):
    resp = MagicMock()
    resp.status_code = status_code
    resp.ok = 200 <= status_code < 300
    resp.json.return_value = json_data if json_data is not None else {}
    resp.content = content
    return resp


@pytest.fixture()
def app():
    application = create_app(
        {
            "TESTING": True,
            "OPENWEATHER_API_KEY": "test-dummy-key",
        }
    )
    return application


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def mock_session(app, monkeypatch):
    session_mock = MagicMock()
    ow_client = app.extensions["openweather_client"]
    monkeypatch.setattr(ow_client, "session", session_mock)
    return session_mock
