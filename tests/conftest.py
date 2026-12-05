import pytest

from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.seed import seed_demo


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.drop_all()
        db.create_all()
        seed_demo(force=True)
    yield app


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def member_client(app):
    client = app.test_client()
    response = client.post(
        "/auth/login", data={"username": "member", "password": "Member123!"}
    )
    assert response.status_code == 302
    return client


@pytest.fixture()
def officer_client(app):
    client = app.test_client()
    response = client.post(
        "/auth/login", data={"username": "officer", "password": "Officer123!"}
    )
    assert response.status_code == 302
    return client


@pytest.fixture()
def admin_client(app):
    client = app.test_client()
    response = client.post(
        "/auth/login", data={"username": "admin", "password": "Admin123!"}
    )
    assert response.status_code == 302
    return client
