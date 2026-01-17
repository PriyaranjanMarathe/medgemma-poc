"""Tests for backend API."""

import pytest
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


def test_root(client):
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "MedGemma POC API"


def test_health(client):
    """Test health endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "model_loaded" in data
    assert "device" in data


def test_analyze_no_images(client):
    """Test analyze endpoint without images."""
    response = client.post(
        "/api/analyze",
        data={"prompt": "test prompt"},
    )
    assert response.status_code == 400


def test_history(client):
    """Test history endpoint."""
    response = client.get("/api/history")
    assert response.status_code == 200
    data = response.json()
    assert "conversations" in data
