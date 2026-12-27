"""Tests for health, current weather, forecast, and One Call 3.0 endpoints."""

from tests.conftest import make_mock_response


def test_health_never_exposes_api_key(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["status"] == "ok"
    assert data["api_key_configured"] is True
    assert "test-dummy-key" not in resp.get_data(as_text=True)


def test_current_weather_success_and_cache(client, mock_session):
    sample = {"name": "London", "main": {"temp": 14.2}}
    mock_session.get.return_value = make_mock_response(json_data=sample)

    first = client.get("/api/weather/current?q=London&units=metric")
    assert first.status_code == 200
    assert first.headers["X-Cache"] == "MISS"
    assert first.get_json() == sample

    second = client.get("/api/weather/current?q=London&units=metric")
    assert second.status_code == 200
    assert second.headers["X-Cache"] == "HIT"
    assert mock_session.get.call_count == 1


def test_current_weather_missing_location_returns_400(client):
    resp = client.get("/api/weather/current")
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "INVALID_PARAMETER"


def test_current_weather_invalid_units_returns_400(client):
    resp = client.get("/api/weather/current?q=London&units=kelvin")
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "INVALID_PARAMETER"


def test_forecast_validates_cnt_bounds(client):
    resp = client.get("/api/weather/forecast?q=London&cnt=41")
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "INVALID_PARAMETER"


def test_forecast_success(client, mock_session):
    sample = {"cnt": 2, "city": {"name": "Paris"}, "list": []}
    mock_session.get.return_value = make_mock_response(json_data=sample)

    resp = client.get("/api/weather/forecast?q=Paris&cnt=2")
    assert resp.status_code == 200
    assert resp.get_json()["city"]["name"] == "Paris"


def test_onecall_subscription_error_401(client, mock_session):
    mock_session.get.return_value = make_mock_response(
        status_code=401,
        json_data={"message": "Invalid API key"},
    )
    resp = client.get("/api/weather/onecall?lat=51.5085&lon=-0.1257&exclude=minutely")
    assert resp.status_code == 401
    err = resp.get_json()["error"]
    assert err["code"] == "UPSTREAM_AUTH_ERROR"
    assert "One Call" in err["message"]


def test_onecall_invalid_exclude(client):
    resp = client.get("/api/weather/onecall?lat=51.5&lon=-0.1&exclude=bogus")
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "INVALID_PARAMETER"
