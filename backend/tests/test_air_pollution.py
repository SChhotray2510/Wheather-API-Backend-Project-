"""Tests for air pollution endpoint (current, forecast, history)."""

from tests.conftest import make_mock_response


def test_air_pollution_current_success(client, mock_session):
    sample = {"list": [{"main": {"aqi": 2}, "components": {"pm2_5": 8.4}}]}
    mock_session.get.return_value = make_mock_response(json_data=sample)

    resp = client.get("/api/air-pollution?lat=51.5&lon=-0.1&mode=current")
    assert resp.status_code == 200
    assert resp.get_json()["list"][0]["main"]["aqi"] == 2


def test_air_pollution_history_requires_start_end(client):
    resp = client.get("/api/air-pollution?lat=51.5&lon=-0.1&mode=history")
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "INVALID_PARAMETER"


def test_air_pollution_history_rejects_inverted_range(client):
    resp = client.get("/api/air-pollution?lat=51.5&lon=-0.1&mode=history&start=200&end=100")
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "INVALID_PARAMETER"


def test_air_pollution_invalid_mode(client):
    resp = client.get("/api/air-pollution?lat=51.5&lon=-0.1&mode=yearly")
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "INVALID_PARAMETER"
