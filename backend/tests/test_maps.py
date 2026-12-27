"""Tests for weather map tile proxy endpoint."""

from tests.conftest import make_mock_response

FAKE_PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16


def test_map_tile_success_and_cache(client, mock_session):
    mock_session.get.return_value = make_mock_response(content=FAKE_PNG)

    first = client.get("/api/maps/temp_new/2/1/1.png")
    assert first.status_code == 200
    assert first.mimetype == "image/png"
    assert first.headers["X-Cache"] == "MISS"
    assert first.data == FAKE_PNG

    second = client.get("/api/maps/temp_new/2/1/1.png")
    assert second.status_code == 200
    assert second.headers["X-Cache"] == "HIT"
    assert mock_session.get.call_count == 1


def test_map_tile_disallowed_layer(client):
    resp = client.get("/api/maps/evil_layer/1/0/0.png")
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "INVALID_PARAMETER"


def test_map_tile_out_of_bounds_coordinates(client):
    resp = client.get("/api/maps/clouds_new/1/2/0.png")
    assert resp.status_code == 400
    assert resp.get_json()["error"]["code"] == "INVALID_PARAMETER"
