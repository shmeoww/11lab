# python-app/tests/test_api.py
import requests

BASE_URL = "http://localhost:8000"

def test_read_root():
    """GET / → статус 200, {"message": "Hello World"}"""
    response = requests.get(f"{BASE_URL}/")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello World"}

def test_health():
    """GET /health → статус 200, {"status": "ok"}"""
    response = requests.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_invalid_endpoint():
    """GET /invalid → статус 404"""
    response = requests.get(f"{BASE_URL}/invalid")
    assert response.status_code == 404

def test_root_method_not_allowed():
    """POST / → статус 405 (метод не разрешен)"""
    response = requests.post(f"{BASE_URL}/")
    assert response.status_code == 405

def test_health_method_not_allowed():
    """PUT /health → статус 405"""
    response = requests.put(f"{BASE_URL}/health")
    assert response.status_code == 405

def test_root_response_content_type():
    """GET / → Content-Type содержит application/json"""
    response = requests.get(f"{BASE_URL}/")
    assert response.headers.get("Content-Type", "").startswith("application/json")

def test_health_response_content_type():
    """GET /health → Content-Type содержит application/json"""
    response = requests.get(f"{BASE_URL}/health")
    assert response.headers.get("Content-Type", "").startswith("application/json")

def test_root_response_structure():
    """GET / → ответ содержит ключ 'message'"""
    response = requests.get(f"{BASE_URL}/")
    data = response.json()
    assert "message" in data
    assert isinstance(data["message"], str)

def test_health_response_structure():
    """GET /health → ответ содержит ключ 'status' со значением 'ok'"""
    response = requests.get(f"{BASE_URL}/health")
    data = response.json()
    assert "status" in data
    assert data["status"] == "ok"
    assert isinstance(data["status"], str)

def test_multiple_requests():
    """Проверка стабильности при множественных запросах"""
    for _ in range(10):
        response = requests.get(f"{BASE_URL}/")
        assert response.status_code == 200
        assert response.json()["message"] == "Hello World"