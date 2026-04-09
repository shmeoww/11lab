"""
Тесты для File Reader API
Запуск: pytest file-reader/tests/test_api.py -v
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Добавляем путь к file-reader в sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

from main import app

# Для тестов используем временную директорию вместо /data
TEST_DATA_DIR = Path(tempfile.mkdtemp())

# Подменяем DATA_DIR в модуле main
import main
main.DATA_DIR = TEST_DATA_DIR

# Создаем тестовый клиент
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_teardown():
    """Фикстура для очистки перед каждым тестом"""
    # Очищаем тестовую директорию перед тестом
    for item in TEST_DATA_DIR.iterdir():
        if item.is_file():
            item.unlink()
        elif item.is_dir():
            shutil.rmtree(item)
    
    yield
    
    # Очищаем после теста
    for item in TEST_DATA_DIR.iterdir():
        if item.is_file():
            item.unlink()
        elif item.is_dir():
            shutil.rmtree(item)


# ============ ТЕСТ 1: Корневой эндпоинт ============
def test_root_endpoint():
    """Тест 1: Проверка корневого эндпоинта GET /"""
    response = client.get("/")
    
    assert response.status_code == 200
    assert "app" in response.json()
    assert "version" in response.json()
    assert "endpoints" in response.json()
    assert response.json()["app"] == "File Reader API"


# ============ ТЕСТ 2: Health check ============
def test_health_endpoint():
    """Тест 2: Проверка эндпоинта GET /health"""
    response = client.get("/health")
    
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert data["status"] == "ok"


# ============ ТЕСТ 3: Список файлов (пустая папка) ============
def test_list_files_empty():
    """Тест 3: GET /files с пустой директорией"""
    response = client.get("/files")
    
    assert response.status_code == 200
    assert response.json()["files"] == []


# ============ ТЕСТ 4: Список файлов (с файлами) ============
def test_list_files_with_files():
    """Тест 4: GET /files с существующими файлами"""
    (TEST_DATA_DIR / "file1.txt").write_text("content1")
    (TEST_DATA_DIR / "file2.txt").write_text("content2")
    (TEST_DATA_DIR / "subdir").mkdir()
    
    response = client.get("/files")
    
    assert response.status_code == 200
    files = response.json()["files"]
    assert len(files) == 2
    assert "file1.txt" in files
    assert "file2.txt" in files
    assert "subdir" not in files


# ============ ТЕСТ 5: Чтение существующего файла ============
def test_read_file_success():
    """Тест 5: GET /read/{filename} - успешное чтение"""
    filename = "test.txt"
    content = "Hello, World!"
    (TEST_DATA_DIR / filename).write_text(content)
    
    response = client.get(f"/read/{filename}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["filename"] == filename
    assert data["content"] == content


# ============ ТЕСТ 6: Чтение несуществующего файла (404) ============
def test_read_file_not_found():
    """Тест 6: GET /read/{filename} - файл не найден (404)"""
    response = client.get("/read/nonexistent.txt")
    
    assert response.status_code == 404
    data = response.json()
    assert data["detail"]["error"] == "file_not_found"
    assert data["detail"]["filename"] == "nonexistent.txt"


# ============ ТЕСТ 7: Чтение директории вместо файла (400) ============
def test_read_directory_instead_of_file():
    """Тест 7: GET /read/{filename} - попытка прочитать директорию (400)"""
    subdir = "mydir"
    (TEST_DATA_DIR / subdir).mkdir()
    
    response = client.get(f"/read/{subdir}")
    
    assert response.status_code == 400
    data = response.json()
    assert data["detail"]["error"] == "not_a_file"
    assert data["detail"]["filename"] == subdir


# ============ ТЕСТ 8: Чтение пустого файла ============
def test_read_empty_file():
    """Тест 8: GET /read/{filename} - чтение пустого файла"""
    filename = "empty.txt"
    (TEST_DATA_DIR / filename).write_text("")
    
    response = client.get(f"/read/{filename}")
    
    assert response.status_code == 200
    assert response.json()["content"] == ""
    assert response.json()["size"] == 0


# ============ ТЕСТ 9: Чтение файла с русским текстом ============
def test_read_file_russian():
    """Тест 9: GET /read/{filename} - чтение файла с русским текстом"""
    filename = "russian.txt"
    content = "Привет, мир!"
    (TEST_DATA_DIR / filename).write_text(content, encoding='utf-8')
    
    response = client.get(f"/read/{filename}")
    
    assert response.status_code == 200
    assert "Привет" in response.json()["content"]


# ============ ТЕСТ 10: Сортировка файлов ============
def test_files_sorted():
    """Тест 10: Проверка алфавитной сортировки файлов"""
    (TEST_DATA_DIR / "zebra.txt").write_text("z")
    (TEST_DATA_DIR / "apple.txt").write_text("a")
    (TEST_DATA_DIR / "monkey.txt").write_text("m")
    
    response = client.get("/files")
    
    files = response.json()["files"]
    assert files == ["apple.txt", "monkey.txt", "zebra.txt"]