"""Tests for direct and reverse geocoding endpoints."""

from tests.conftest import make_mock_response


def test_geo_direct_success(client, mock_session):
    sample = [{"name": "Tokyo", "lat": 35.6828, "lon": 139.7595, "country": "JP"}]
    mock_session.get.return_value = make_mock_response(json_data=sample)

    resp = client.get("/api/geo/direct?q=Tokyo&limit=1")
    assert resp.status_code == 200
    assert resp.get_json()[0]["name"] == "Tokyo"


def test_geo_direct_missing_query(client):
    resp = client.get("/api/geo/direct")
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "INVALID_PARAMETER"


def test_geo_reverse_success(client, mock_session):
    sample = [{"name": "Tokyo", "country": "JP"}]
    mock_session.get.return_value = make_mock_response(json_data=sample)

    resp = client.get("/api/geo/reverse?lat=35.6828&lon=139.7595&limit=1")
    assert resp.status_code == 200
    assert resp.get_json()[0]["country"] == "JP"


def test_geo_reverse_out_of_range_lat(client):
    resp = client.get("/api/geo/reverse?lat=120&lon=10")
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "INVALID_PARAMETER"
