def test_register_success(client):
    response = client.post(
        "/api/auth/register",
        json={
            "username": "daksh",
            "email": "daksh@gmail.com",
            "password": "Password123",
        },
    )

    assert response.status_code == 201
    assert response.get_json()["user"]["email"] == "daksh@gmail.com"


def test_register_duplicate_email(client):
    payload = {
        "username": "daksh",
        "email": "daksh@gmail.com",
        "password": "Password123",
    }
    client.post("/api/auth/register", json=payload)
    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 400
    assert "already registered" in response.get_json()["error"]


def test_login_success(client):
    client.post(
        "/api/auth/register",
        json={
            "username": "daksh",
            "email": "daksh@gmail.com",
            "password": "Password123",
        },
    )
    response = client.post(
        "/api/auth/login",
        json={"email": "daksh@gmail.com", "password": "Password123"},
    )

    assert response.status_code == 200
    assert "access_token" in response.get_json()


def test_login_failure(client):
    response = client.post(
        "/api/auth/login",
        json={"email": "missing@gmail.com", "password": "wrong"},
    )

    assert response.status_code == 401

