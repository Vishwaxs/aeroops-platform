"""Integration tests for the booking seat-inventory transaction."""

from __future__ import annotations

SINGLE_SEAT_FLIGHT = {
    "flight_number": "QP7777",
    "origin": "BOM",
    "destination": "GOI",
    "departure_time": "2030-02-01T06:00:00Z",
    "arrival_time": "2030-02-01T07:00:00Z",
    "aircraft": "A320",
    "total_seats": 1,
}


def _create_flight(client, headers, payload=SINGLE_SEAT_FLIGHT) -> int:
    response = client.post("/api/v1/flights", json=payload, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()["id"]


def test_booking_decrements_seats_then_sells_out(client, ops_headers):
    flight_id = _create_flight(client, ops_headers)

    first = client.post(
        "/api/v1/bookings",
        json={"flight_id": flight_id, "passenger_name": "Asha Rao"},
        headers=ops_headers,
    )
    assert first.status_code == 201
    assert first.json()["status"] == "confirmed"

    flight = client.get(f"/api/v1/flights/{flight_id}", headers=ops_headers).json()
    assert flight["available_seats"] == 0

    sold_out = client.post(
        "/api/v1/bookings",
        json={"flight_id": flight_id, "passenger_name": "Late Comer"},
        headers=ops_headers,
    )
    assert sold_out.status_code == 409


def test_cancel_booking_restores_a_seat(client, ops_headers):
    flight_id = _create_flight(client, ops_headers)
    booking = client.post(
        "/api/v1/bookings",
        json={"flight_id": flight_id, "passenger_name": "Asha Rao"},
        headers=ops_headers,
    ).json()

    cancelled = client.post(f"/api/v1/bookings/{booking['id']}/cancel", headers=ops_headers)
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"

    flight = client.get(f"/api/v1/flights/{flight_id}", headers=ops_headers).json()
    assert flight["available_seats"] == 1


def test_booking_unknown_flight_returns_404(client, ops_headers):
    response = client.post(
        "/api/v1/bookings",
        json={"flight_id": 999999, "passenger_name": "Nobody"},
        headers=ops_headers,
    )
    assert response.status_code == 404
