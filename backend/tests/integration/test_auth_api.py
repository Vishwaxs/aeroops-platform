"""Integration tests for authentication and RBAC."""

from __future__ import annotations


def test_register_forces_viewer_role(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "newcomer@example.com",
            "full_name": "New Comer",
            "password": "password123",
            "role": "admin",  # attempted privilege escalation
        },
    )
    assert response.status_code == 201
    assert response.json()["role"] == "viewer"  # forced down


def test_duplicate_registration_conflicts(client):
    payload = {
        "email": "dupe@example.com",
        "full_name": "Dupe",
        "password": "password123",
    }
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    assert client.post("/api/v1/auth/register", json=payload).status_code == 409


def test_login_and_profile(client, seed_users):
    headers = {
        "Authorization": "Bearer "
        + client.post(
            "/api/v1/auth/login",
            data={"username": "admin@aeroops.dev", "password": "admin12345"},
        ).json()["access_token"]
    }
    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "admin@aeroops.dev"
    assert me.json()["role"] == "admin"


def test_login_with_wrong_password_is_unauthorized(client, seed_users):
    response = client.post(
        "/api/v1/auth/login",
        data={"username": "admin@aeroops.dev", "password": "totally-wrong"},
    )
    assert response.status_code == 401


def test_protected_endpoint_requires_token(client):
    assert client.get("/api/v1/flights").status_code == 401


def test_admin_only_user_creation_forbidden_for_ops(client, ops_headers):
    response = client.post(
        "/api/v1/auth/users",
        json={"email": "x@y.com", "full_name": "X", "password": "password123", "role": "ops"},
        headers=ops_headers,
    )
    assert response.status_code == 403
