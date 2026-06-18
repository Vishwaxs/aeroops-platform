"""Integration tests for the flights resource and its RBAC + validation."""

from __future__ import annotations

VALID_FLIGHT = {
    "flight_number": "QP9001",
    "origin": "blr",  # lower-case on purpose: should be normalised to BLR
    "destination": "DEL",
    "departure_time": "2030-01-01T10:00:00Z",
    "arrival_time": "2030-01-01T12:30:00Z",
    "aircraft": "A320neo",
    "total_seats": 180,
}


def test_ops_can_create_flight_and_seats_initialise(client, ops_headers):
    response = client.post("/api/v1/flights", json=VALID_FLIGHT, headers=ops_headers)
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["origin"] == "BLR"  # normalised
    assert body["available_seats"] == body["total_seats"] == 180
    assert body["status"] == "scheduled"


def test_viewer_cannot_create_flight(client, viewer_headers):
    response = client.post("/api/v1/flights", json=VALID_FLIGHT, headers=viewer_headers)
    assert response.status_code == 403


def test_create_flight_rejects_arrival_before_departure(client, ops_headers):
    bad = {**VALID_FLIGHT, "arrival_time": "2030-01-01T09:00:00Z"}
    response = client.post("/api/v1/flights", json=bad, headers=ops_headers)
    assert response.status_code == 422


def test_get_unknown_flight_returns_404(client, ops_headers):
    assert client.get("/api/v1/flights/424242", headers=ops_headers).status_code == 404


def test_list_filters_by_origin(client, ops_headers):
    client.post("/api/v1/flights", json=VALID_FLIGHT, headers=ops_headers)
    response = client.get("/api/v1/flights", params={"origin": "BLR"}, headers=ops_headers)
    assert response.status_code == 200
    assert all(flight["origin"] == "BLR" for flight in response.json())
    assert len(response.json()) >= 1


def test_admin_can_delete_flight(client, admin_headers):
    created = client.post("/api/v1/flights", json=VALID_FLIGHT, headers=admin_headers).json()
    deleted = client.delete(f"/api/v1/flights/{created['id']}", headers=admin_headers)
    assert deleted.status_code == 200
    assert client.get(f"/api/v1/flights/{created['id']}", headers=admin_headers).status_code == 404
