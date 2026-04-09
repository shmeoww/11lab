"""
Тесты для проверки общего режима работы двух контейнеров через общий volume.
Запуск: pytest tests/test_shared_mode.py -v -s
"""

import subprocess
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

import pytest
import requests

# Конфигурация
DATA_DIR = Path("./data")
READER_URL = "http://localhost:8001"
APP_URL = "http://localhost:8000"


class TestSharedMode:
    """Тесты общего режима работы двух контейнеров"""

    # ============ ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ============
    
    def _run_compose(self, command: str) -> subprocess.CompletedProcess:
        """Выполняет команду docker-compose"""
        return subprocess.run(
            command.split(),
            capture_output=True,
            text=True
        )
    
    def _start_containers(self):
        """Запускает контейнеры через docker-compose"""
        print("🚀 Запуск контейнеров...")
        
        # Очистка перед запуском
        subprocess.run(["docker-compose", "down"], capture_output=True)
        
        # Создаем папку data
        DATA_DIR.mkdir(exist_ok=True)
        
        # Запускаем
        result = self._run_compose("docker-compose up -d")
        if result.returncode != 0:
            pytest.fail(f"Не удалось запустить контейнеры: {result.stderr}")
        
        # Ждем запуска
        self._wait_for_services()
        print("✅ Контейнеры запущены")
    
    def _stop_containers(self):
        """Останавливает контейнеры"""
        print("🛑 Остановка контейнеров...")
        self._run_compose("docker-compose down")
    
    def _wait_for_services(self, max_retries: int = 15) -> bool:
        """Ожидает доступности обоих сервисов"""
        reader_ready = False
        app_ready = False
        
        for _ in range(max_retries):
            # Проверяем file-reader
            if not reader_ready:
                try:
                    response = requests.get(f"{READER_URL}/health", timeout=2)
                    if response.status_code == 200:
                        reader_ready = True
                        print("   ✅ file-reader готов")
                except:
                    pass
            
            # Проверяем python-app
            if not app_ready:
                try:
                    response = requests.get(f"{APP_URL}/health", timeout=2)
                    if response.status_code == 200:
                        app_ready = True
                        print("   ✅ python-app готов")
                except:
                    pass
            
            if reader_ready and app_ready:
                return True
            
            time.sleep(1)
        
        return False
    
    def _get_running_containers(self) -> set:
        """Возвращает множество имен запущенных контейнеров"""
        result = subprocess.run(
            ["docker", "ps", "--format", "{{.Names}}"],
            capture_output=True,
            text=True
        )
        return set(result.stdout.strip().split('\n')) if result.stdout.strip() else set()
    
    def _create_test_file(self, filename: str, content: str) -> Path:
        """Создает тестовый файл в папке data"""
        file_path = DATA_DIR / filename
        file_path.write_text(content, encoding='utf-8')
        return file_path
    
    def _cleanup_test_files(self):
        """Удаляет тестовые файлы"""
        for file in DATA_DIR.glob("test_*.txt"):
            file.unlink()
        for file in DATA_DIR.glob("concurrent_*.txt"):
            file.unlink()
    
    def _stop_container(self, container_name: str):
        """Останавливает конкретный контейнер"""
        subprocess.run(["docker", "stop", container_name], capture_output=True)
    
    def _start_container(self, container_name: str):
        """Запускает конкретный контейнер"""
        subprocess.run(["docker", "start", container_name], capture_output=True)

    # ============ ТЕСТ 1: Оба контейнера работают одновременно ============
    def test_both_containers_run_simultaneously(self):
        """
        Тест 1: Проверка одновременной работы обоих контейнеров
        - Запустить docker-compose up -d
        - Проверить, что оба контейнера запущены
        - Проверить, что python-app отвечает на /health
        - Проверить, что file-reader отвечает на /files
        """
        print("\n" + "=" * 60)
        print("ТЕСТ 1: Одновременная работа контейнеров")
        print("=" * 60)
        
        try:
            self._start_containers()
            
            # Проверка запущенных контейнеров
            running = self._get_running_containers()
            assert any("app" in c or "python-app" in c for c in running), \
                "python-app не запущен"
            assert any("reader" in c or "file-reader" in c for c in running), \
                "file-reader не запущен"
            print(f"   📦 Запущенные контейнеры: {running}")
            
            # Проверка python-app /health
            response_app = requests.get(f"{APP_URL}/health", timeout=5)
            assert response_app.status_code == 200
            assert response_app.json().get("status") == "ok"
            print("   ✅ python-app /health: ok")
            
            # Проверка file-reader /files
            response_reader = requests.get(f"{READER_URL}/files", timeout=5)
            assert response_reader.status_code == 200
            assert "files" in response_reader.json()
            print("   ✅ file-reader /files: ok")
            
        finally:
            self._stop_containers()
            self._cleanup_test_files()

    # ============ ТЕСТ 2: Обмен данными между контейнерами ============
    def test_data_sharing_between_containers(self):
        """
        Тест 2: Проверка обмена данными через volume
        - Создать файл в папке ./data
        - Проверить что file-reader видит файл через /read
        - Проверить что файл есть в списке /files
        """
        print("\n" + "=" * 60)
        print("ТЕСТ 2: Обмен данными между контейнерами")
        print("=" * 60)
        
        try:
            self._start_containers()
            
            # Создаем тестовый файл
            filename = "test_shared_data.txt"
            content = "Shared data between containers\nLine 2\nLine 3"
            file_path = self._create_test_file(filename, content)
            print(f"   📄 Создан файл: {filename}")
            print(f"      Путь: {file_path}")
            
            # Даем время на синхронизацию
            time.sleep(1)
            
            # Проверка через /files
            response_files = requests.get(f"{READER_URL}/files", timeout=5)
            assert response_files.status_code == 200
            files = response_files.json().get("files", [])
            assert filename in files, f"Файл {filename} не найден в /files: {files}"
            print("   ✅ Файл найден в /files")
            
            # Проверка через /read
            response_read = requests.get(f"{READER_URL}/read/{filename}", timeout=5)
            assert response_read.status_code == 200
            data = response_read.json()
            assert data["filename"] == filename
            assert data["content"] == content
            print("   ✅ Содержимое файла прочитано корректно")
            print(f"      Размер: {data['size']} байт")
            
        finally:
            self._stop_containers()
            self._cleanup_test_files()

    # ============ ТЕСТ 3: Сохранность данных после перезапуска ============
    def test_data_persistence_after_restart(self):
        """
        Тест 3: Проверка сохранности данных после перезапуска
        - Создать файл
        - Остановить контейнеры
        - Запустить снова
        - Проверить что файл доступен
        """
        print("\n" + "=" * 60)
        print("ТЕСТ 3: Сохранность данных после перезапуска")
        print("=" * 60)
        
        filename = "test_persistence.txt"
        content = "This data should survive container restart!"
        
        try:
            # Первый запуск и создание файла
            self._start_containers()
            self._create_test_file(filename, content)
            print(f"   📄 Создан файл: {filename}")
            
            # Проверяем что файл доступен
            response = requests.get(f"{READER_URL}/read/{filename}", timeout=5)
            assert response.status_code == 200
            print("   ✅ Файл доступен до перезапуска")
            
            # Останавливаем контейнеры
            print("   🔄 Остановка контейнеров...")
            self._stop_containers()
            
            # Проверяем что файл остался на хосте
            host_file = DATA_DIR / filename
            assert host_file.exists(), "Файл исчез с хоста после остановки!"
            print("   ✅ Файл сохранился на хосте")
            
            # Запускаем снова
            print("   🔄 Повторный запуск...")
            self._start_containers()
            
            # Проверяем что файл снова доступен
            response = requests.get(f"{READER_URL}/read/{filename}", timeout=5)
            assert response.status_code == 200
            data = response.json()
            assert data["content"] == content
            print("   ✅ Файл доступен после перезапуска")
            print(f"      Содержимое: {data['content'][:50]}...")
            
        finally:
            self._stop_containers()
            self._cleanup_test_files()

    # ============ ТЕСТ 4: Конкурентное чтение и запись ============
    def test_concurrent_read_write(self):
        """
        Тест 4: Проверка конкурентного доступа
        - В 3 потоках писать файлы
        - В 3 потоках читать файлы
        - Проверить корректность данных
        """
        print("\n" + "=" * 60)
        print("ТЕСТ 4: Конкурентное чтение и запись")
        print("=" * 60)
        
        test_files = {
            "concurrent_1.txt": "Content for file 1",
            "concurrent_2.txt": "Content for file 2",
            "concurrent_3.txt": "Content for file 3"
        }
        
        def write_file(filename: str, content: str) -> bool:
            """Поток записи файла"""
            try:
                time.sleep(0.1)
                file_path = DATA_DIR / filename
                file_path.write_text(content, encoding='utf-8')
                print(f"      ✏️ Записан: {filename}")
                return True
            except Exception as e:
                print(f"      ❌ Ошибка записи {filename}: {e}")
                return False
        
        def read_file(filename: str, expected_content: str) -> bool:
            """Поток чтения файла через API"""
            try:
                time.sleep(0.2)
                response = requests.get(f"{READER_URL}/read/{filename}", timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    success = data["content"] == expected_content
                    if success:
                        print(f"      📖 Прочитан: {filename}")
                    return success
                return False
            except Exception as e:
                print(f"      ❌ Ошибка чтения {filename}: {e}")
                return False
        
        try:
            self._start_containers()
            print("   🔄 Запуск 3 потоков записи и 3 потоков чтения...")
            
            results = []
            with ThreadPoolExecutor(max_workers=6) as executor:
                # Запускаем запись
                write_futures = [
                    executor.submit(write_file, name, content)
                    for name, content in test_files.items()
                ]
                
                # Ждем завершения записи
                for future in as_completed(write_futures):
                    results.append(("write", future.result()))
                
                # Запускаем чтение
                read_futures = [
                    executor.submit(read_file, name, content)
                    for name, content in test_files.items()
                ]
                
                # Ждем завершения чтения
                for future in as_completed(read_futures):
                    results.append(("read", future.result()))
            
            # Проверяем результаты
            write_success = all(r[1] for r in results if r[0] == "write")
            read_success = all(r[1] for r in results if r[0] == "read")
            
            assert write_success, "Не все операции записи успешны"
            assert read_success, "Не все операции чтения успешны"
            
            print("   ✅ Все 3 записи и 3 чтения выполнены успешно")
            
        finally:
            self._stop_containers()
            self._cleanup_test_files()

    # ============ ТЕСТ 5: Независимость контейнеров ============
    def test_container_independence(self):
        """
        Тест 5: Проверка независимости контейнеров
        - Остановить python-app
        - Проверить что file-reader продолжает работать
        - Запустить python-app снова
        """
        print("\n" + "=" * 60)
        print("ТЕСТ 5: Независимость контейнеров")
        print("=" * 60)
        
        try:
            self._start_containers()
            
            # Находим имя контейнера python-app
            result = subprocess.run(
                ["docker", "ps", "--filter", "name=app", "--format", "{{.Names}}"],
                capture_output=True,
                text=True
            )
            app_container = result.stdout.strip().split('\n')[0] if result.stdout.strip() else "python-app"
            print(f"   📦 Контейнер python-app: {app_container}")
            
            # Проверяем что оба работают
            assert requests.get(f"{READER_URL}/health", timeout=5).status_code == 200
            assert requests.get(f"{APP_URL}/health", timeout=5).status_code == 200
            print("   ✅ Оба контейнера работают")
            
            # Останавливаем python-app
            print("   🛑 Остановка python-app...")
            self._stop_container(app_container)
            time.sleep(2)
            
            # Проверяем что python-app недоступен
            try:
                requests.get(f"{APP_URL}/health", timeout=2)
                pytest.fail("python-app должен быть недоступен")
            except:
                print("   ✅ python-app недоступен (ожидаемо)")
            
            # Проверяем что file-reader работает
            response = requests.get(f"{READER_URL}/files", timeout=5)
            assert response.status_code == 200
            print("   ✅ file-reader продолжает работать")
            
            # Запускаем python-app снова
            print("   🚀 Запуск python-app...")
            self._start_container(app_container)
            time.sleep(3)
            
            # Проверяем что оба снова работают
            assert requests.get(f"{APP_URL}/health", timeout=5).status_code == 200
            assert requests.get(f"{READER_URL}/health", timeout=5).status_code == 200
            print("   ✅ Оба контейнера снова работают")
            
        finally:
            self._stop_containers()
            self._cleanup_test_files()

    # ============ ТЕСТ 6: Корректность монтирования volume ============
    def test_volume_mount_correctness(self):
        """
        Тест 6: Проверка корректности монтирования volume
        - Создать файл в корне /data на хосте
        - Проверить что file-reader видит файл через API
        - Проверить что python-app видит файл через docker exec
        """
        print("\n" + "=" * 60)
        print("ТЕСТ 6: Корректность монтирования volume")
        print("=" * 60)
        
        filename = "test_volume_mount.txt"
        content = "Testing volume mount correctness"
        
        try:
            self._start_containers()
            
            # Создаем файл в корне data/
            file_path = self._create_test_file(filename, content)
            print(f"   📄 Создан файл: {filename}")
            
            time.sleep(1)
            
            # Проверка через file-reader API /files
            response_files = requests.get(f"{READER_URL}/files", timeout=5)
            assert response_files.status_code == 200
            files = response_files.json().get("files", [])
            assert filename in files, f"Файл {filename} не найден в /files: {files}"
            print("   ✅ file-reader видит файл через API /files")
            
            # Проверка через file-reader API /read
            response_read = requests.get(f"{READER_URL}/read/{filename}", timeout=5)
            assert response_read.status_code == 200
            data = response_read.json()
            assert data["filename"] == filename
            assert data["content"] == content
            print("   ✅ file-reader читает содержимое через API /read")
            
            # Проверка внутри python-app через docker exec
            result_app = subprocess.run(
                ["docker", "exec", "python-app", "cat", f"/data/{filename}"],
                capture_output=True,
                text=True
            )
            assert result_app.returncode == 0
            assert content in result_app.stdout
            print("   ✅ python-app видит и читает файл через volume")
            
            # Проверка внутри file-reader через docker exec
            result_reader = subprocess.run(
                ["docker", "exec", "file-reader", "cat", f"/data/{filename}"],
                capture_output=True,
                text=True
            )
            assert result_reader.returncode == 0
            assert content in result_reader.stdout
            print("   ✅ file-reader имеет прямой доступ к файлу")
            
            # Проверка что файл существует на хосте
            host_file = DATA_DIR / filename
            assert host_file.exists()
            assert host_file.read_text() == content
            print("   ✅ Файл корректно сохранен на хосте")
            
        finally:
            self._stop_containers()
            self._cleanup_test_files()


# ============ ЗАПУСК ТЕСТОВ ============
if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s", "--tb=short"])