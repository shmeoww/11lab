# py-rust-app/tests/test_api.py

import pytest
import requests
import json
from typing import Dict, Any

# Базовый URL API
BASE_URL = "http://127.0.0.1:8000"


class TestHealthEndpoint:
    """Тесты для эндпоинта /health"""
    
    def test_health_returns_200(self):
        """Проверка что /health возвращает статус 200"""
        response = requests.get(f"{BASE_URL}/health")
        assert response.status_code == 200
    
    def test_health_returns_correct_json(self):
        """Проверка что /health возвращает правильный JSON"""
        response = requests.get(f"{BASE_URL}/health")
        data = response.json()
        assert data == {"status": "ok"}
    
    def test_health_content_type(self):
        """Проверка что Content-Type содержит application/json"""
        response = requests.get(f"{BASE_URL}/health")
        assert "application/json" in response.headers["Content-Type"]


class TestCalculateEndpoint:
    """Тесты для эндпоинта /calculate"""
    
    def test_calculate_valid_basic(self):
        """Базовый тест: [1,2,3] -> 14"""
        payload = {"numbers": [1, 2, 3]}
        response = requests.post(f"{BASE_URL}/calculate", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        assert data == {"sum_squares": 14}
    
    def test_calculate_valid_large(self):
        """Тест с большими числами"""
        payload = {"numbers": [10, 20, 30]}
        response = requests.post(f"{BASE_URL}/calculate", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        assert data == {"sum_squares": 100 + 400 + 900}  # 1400
    
    def test_calculate_valid_negative(self):
        """Тест с отрицательными числами"""
        payload = {"numbers": [-1, -2, -3]}
        response = requests.post(f"{BASE_URL}/calculate", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        assert data == {"sum_squares": 14}  # 1 + 4 + 9
    
    def test_calculate_empty(self):
        """Тест с пустым массивом"""
        payload = {"numbers": []}
        response = requests.post(f"{BASE_URL}/calculate", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        assert data == {"sum_squares": 0}
    
    def test_calculate_single_element(self):
        """Тест с одним элементом"""
        payload = {"numbers": [5]}
        response = requests.post(f"{BASE_URL}/calculate", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        assert data == {"sum_squares": 25}
    
    def test_calculate_invalid_json_missing_field(self):
        """Тест: неверный JSON - отсутствует поле 'numbers'"""
        payload = {"data": [1, 2, 3]}
        response = requests.post(f"{BASE_URL}/calculate", json=payload)
        
        assert response.status_code == 422  # FastAPI validation error
    
    def test_calculate_invalid_json_wrong_type(self):
        """Тест: неверный JSON - поле 'numbers' не массив"""
        payload = {"numbers": "not_an_array"}
        response = requests.post(f"{BASE_URL}/calculate", json=payload)
        
        assert response.status_code == 422  # FastAPI validation error
    
    def test_calculate_invalid_json_string_in_array(self):
        """Тест: неверный JSON - строка вместо числа в массиве"""
        payload = {"numbers": [1, "two", 3]}
        response = requests.post(f"{BASE_URL}/calculate", json=payload)
        
        assert response.status_code == 422  # FastAPI validation error
    
    def test_calculate_invalid_json_float_in_array(self):
        """Тест: неверный JSON - float вместо int в массиве"""
        payload = {"numbers": [1, 2.5, 3]}
        response = requests.post(f"{BASE_URL}/calculate", json=payload)
        
        assert response.status_code == 422  # FastAPI validation error
    
    def test_calculate_malformed_json(self):
        response = requests.post(
            f"{BASE_URL}/calculate",
            data='{"numbers": [1,2,3]',  # Пропущена закрывающая скобка
            headers={"Content-Type": "application/json"}
        )
    
    # FastAPI/Pydantic возвращает 422 для ошибок валидации JSON
        assert response.status_code in [400, 422]
    
    def test_calculate_content_type(self):
        """Проверка что ответ содержит правильный Content-Type"""
        payload = {"numbers": [1, 2, 3]}
        response = requests.post(f"{BASE_URL}/calculate", json=payload)
        
        assert "application/json" in response.headers["Content-Type"]


class TestAPIPerformance:
    """Тесты производительности"""
    
    def test_response_time_health(self):
        """Проверка что /health отвечает быстро (< 50ms)"""
        import time
        
        start = time.time()
        response = requests.get(f"{BASE_URL}/health")
        elapsed = (time.time() - start) * 1000  # в миллисекундах
        
        assert response.status_code == 200
        assert elapsed < 50, f"Response took {elapsed:.2f}ms"
    
    def test_response_time_calculate(self):
        """Проверка что /calculate отвечает быстро (< 100ms)"""
        import time
        
        payload = {"numbers": list(range(1000))}  # 1000 чисел
        
        start = time.time()
        response = requests.post(f"{BASE_URL}/calculate", json=payload)
        elapsed = (time.time() - start) * 1000  # в миллисекундах
        
        assert response.status_code == 200
        assert elapsed < 100, f"Response took {elapsed:.2f}ms"


# Фикстура для проверки доступности сервера перед тестами
@pytest.fixture(scope="session", autouse=True)
def check_server_running():
    """Проверяет что сервер запущен перед выполнением тестов"""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=2)
        assert response.status_code == 200
    except requests.exceptions.ConnectionError:
        pytest.fail(
            f"❌ Сервер не запущен на {BASE_URL}\n"
            f"Запустите сервер командой:\n"
            f"  uvicorn python.main:app --reload"
        )
    except requests.exceptions.Timeout:
        pytest.fail(f"❌ Сервер на {BASE_URL} не отвечает")


if __name__ == "__main__":
    # Для запуска тестов напрямую
    pytest.main([__file__, "-v", "-s"])