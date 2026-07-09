from tests.conftest import auth_headers


def test_register_and_login(client, seeded):
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": "newpatient@example.com",
            "password": "StrongPass!23",
            "first_name": "New",
            "last_name": "Patient",
        },
    )
    assert resp.status_code == 201, resp.text
    body = resp.json()
    assert body["email"] == "newpatient@example.com"
    assert any(r["name"] == "patient" for r in body["roles"])

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "newpatient@example.com", "password": "StrongPass!23"},
    )
    assert login.status_code == 200
    assert "access_token" in login.json()


def test_weak_password_rejected(client, seeded):
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": "weak@example.com", "password": "weak", "first_name": "A", "last_name": "B"},
    )
    assert resp.status_code == 422


def test_me_requires_auth(client, seeded):
    assert client.get("/api/v1/me").status_code == 401
    headers = auth_headers(client, "patient@harrison.health", "Passw0rd!User")
    resp = client.get("/api/v1/me", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "patient@harrison.health"


def test_refresh_token_rotation(client, seeded):
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "patient@harrison.health", "password": "Passw0rd!User"},
    ).json()
    resp = client.post("/api/v1/auth/refresh", json={"refresh_token": login["refresh_token"]})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_rbac_admin_only(client, seeded):
    patient = auth_headers(client, "patient@harrison.health", "Passw0rd!User")
    assert client.get("/api/v1/admin/users", headers=patient).status_code == 403

    admin = auth_headers(client, "admin@harrison.health", "Passw0rd!Admin")
    assert client.get("/api/v1/admin/users", headers=admin).status_code == 200
