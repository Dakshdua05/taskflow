import pytest

from backend.app import create_app
from backend.config import TestingConfig
from backend.extensions import db


@pytest.fixture()
def app():
    app = create_app(TestingConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def auth_headers(client):
    client.post(
        "/api/auth/register",
        json={
            "username": "daksh",
            "email": "daksh@example.com",
            "password": "Password123",
        },
    )
    response = client.post(
        "/api/auth/login",
        json={"email": "daksh@example.com", "password": "Password123"},
    )
    token = response.get_json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

