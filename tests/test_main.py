from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to DevSecOps CI/CD"
    }

def test_security_headers():
    response = client.get("/")

    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["cross-origin-resource-policy"] == "same-origin"
    assert response.headers["cache-control"] == "no-store"

def test_metrics():
    response = client.get("/metrics")

    assert response.status_code == 200
    assert "python_info" in response.text
    assert "http_request_duration_seconds" in response.text
