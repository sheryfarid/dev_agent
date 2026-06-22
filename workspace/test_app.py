import pytest
from app import app

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c

def test_home(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.get_json() == {"message": "Hello, World!"}

def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}

def test_divide_normal(client):
    resp = client.get("/divide?a=10&b=2")
    assert resp.status_code == 200
    assert resp.get_json() == {"result": 5.0}

def test_divide_by_zero(client):
    resp = client.get("/divide?a=10&b=0")
    assert resp.status_code == 400

def test_divide_missing_param(client):
    resp = client.get("/divide?a=10")
    assert resp.status_code == 400

def test_multiply_normal(client):
    resp = client.get("/multiply?a=3&b=4")
    assert resp.status_code == 200
    assert resp.get_json() == {"result": 12.0}

    resp = client.get("/multiply?a=-2&b=4")
    assert resp.status_code == 200
    assert resp.get_json() == {"result": -8.0}

    resp = client.get("/multiply?a=0&b=4")
    assert resp.status_code == 200
    assert resp.get_json() == {"result": 0.0}


def test_multiply_missing_param(client):
    resp = client.get("/multiply?a=3")
    assert resp.status_code == 400
    assert "error" in resp.get_json()


def test_multiply_non_numeric(client):
    resp = client.get("/multiply?a=three&b=four")
    assert resp.status_code == 400
    assert "error" in resp.get_json()
