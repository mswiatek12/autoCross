import pytest
from fastapi.testclient import TestClient

from autocross_engine.infrastructure.web.api import app


@pytest.fixture
def client():
    return TestClient(app)


class TestHealthCheck:
    def test_health_check(self, client: TestClient):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_root_endpoint(self, client: TestClient):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "docs" in data


class TestPartsAPI:
    def test_get_part_not_found(self, client: TestClient):
        response = client.get("/api/v1/parts/NONEXISTENT")
        assert response.status_code == 404
    
    def test_get_substitutes_missing_vin(self, client: TestClient):
        response = client.get("/api/v1/parts/P001/substitutes")
        assert response.status_code in [400, 422]
    
    def test_search_by_category(self, client: TestClient):
        response = client.get("/api/v1/parts/category/silnik")
        assert response.status_code == 200
        data = response.json()
        assert "category" in data
        assert "parts" in data
        assert "count" in data


class TestAPIDocumentation:
    def test_openapi_schema(self, client: TestClient):
        response = client.get("/api/openapi.json")
        assert response.status_code == 200
        schema = response.json()
        assert "openapi" in schema
        assert "paths" in schema
    
    def test_swagger_ui(self, client: TestClient):
        response = client.get("/api/docs")
        assert response.status_code == 200
