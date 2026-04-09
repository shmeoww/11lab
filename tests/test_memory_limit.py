"""
Тесты для проверки поведения контейнера при ограничениях памяти.
Использует ТОЛЬКО существующие эндпоинты.
Запуск: pytest tests/test_memory_limit.py -v -s
"""

import subprocess
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
import requests


# Конфигурация
APP_URL = "http://localhost:8000"
READER_URL = "http://localhost:8001"
MEMORY_LIMIT_MB = 256


class TestMemoryLimit:
    """Тесты поведения при ограничениях памяти"""

    # ============ ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ============
    
    def _run_command(self, cmd: str) -> subprocess.CompletedProcess:
        """Выполняет команду и возвращает результат"""
        return subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    def _start_containers(self):
        """Запускает контейнеры с ограничениями памяти"""
        print("🚀 Запуск контейнеров с ограничениями памяти...")
        
        self._run_command("docker-compose down")
        result = self._run_command("docker-compose --compatibility up -d")
        
        if result.returncode != 0:
            pytest.fail(f"Не удалось запустить контейнеры: {result.stderr}")
        
        self._wait_for_services()
        print("✅ Контейнеры запущены")
    
    def _stop_containers(self):
        """Останавливает контейнеры"""
        print("🛑 Остановка контейнеров...")
        self._run_command("docker-compose down")
    
    def _wait_for_services(self, max_retries: int = 20) -> bool:
        """Ожидает доступности сервисов"""
        for _ in range(max_retries):
            try:
                app_health = requests.get(f"{APP_URL}/health", timeout=2)
                reader_health = requests.get(f"{READER_URL}/health", timeout=2)
                if app_health.status_code == 200 and reader_health.status_code == 200:
                    print("   ✅ Сервисы готовы")
                    return True
            except:
                pass
            time.sleep(1)
        
        pytest.fail("Сервисы не стали доступны")
        return False
    
    def _get_container_stats(self, container_name: str) -> dict:
        """Получает статистику использования ресурсов контейнера"""
        cmd = [
            "docker", "stats", "--no-stream",
            "--format", "{{.MemUsage}}|{{.MemPerc}}",
            container_name
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0 or not result.stdout.strip():
            return {"memory_usage": "N/A", "memory_percent": "N/A"}
        
        parts = result.stdout.strip().split('|')
        if len(parts) >= 2:
            return {
                "memory_usage": parts[0],
                "memory_percent": parts[1]
            }
        
        return {"memory_usage": "N/A", "memory_percent": "N/A"}
    
    def _get_container_status(self, container_name: str) -> str:
        """Получает статус контейнера"""
        cmd = f"docker ps -a --filter name={container_name} --format '{{{{.Status}}}}'"
        result = self._run_command(cmd)
        return result.stdout.strip()
    
    def _check_container_restarted(self, container_name: str) -> bool:
        """Проверяет, был ли контейнер перезапущен"""
        cmd = f"docker inspect {container_name} --format '{{{{.RestartCount}}}}'"
        result = self._run_command(cmd)
        try:
            restart_count = int(result.stdout.strip())
            return restart_count > 0
        except:
            return False
    
    def _create_test_file(self, filename: str, content: str):
        """Создает тестовый файл через file-reader (если есть POST) или через volume"""
        import os
        data_dir = "./data"
        os.makedirs(data_dir, exist_ok=True)
        file_path = os.path.join(data_dir, filename)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return file_path

    # ============ ТЕСТ 1: Проверка ресурсов в покое ============
    def test_01_idle_memory_usage(self):
        """
        Тест 1: Проверка использования памяти в состоянии покоя
        """
        print("\n" + "=" * 60)
        print("ТЕСТ 1: Использование памяти в покое")
        print("=" * 60)
        
        try:
            self._start_containers()
            time.sleep(3)
            
            print("   📊 Статистика памяти:")
            for container in ["python-app", "file-reader"]:
                stats = self._get_container_stats(container)
                print(f"      {container}: {stats['memory_usage']}")
            
            # Проверяем что сервисы отвечают
            assert requests.get(f"{APP_URL}/health", timeout=5).status_code == 200
            assert requests.get(f"{READER_URL}/health", timeout=5).status_code == 200
            print("   ✅ Оба сервиса отвечают")
            
        finally:
            self._stop_containers()

    # ============ ТЕСТ 2: Нагрузка через реальные запросы ============
    def test_02_load_with_real_requests(self):
        """
        Тест 2: Нагрузка на память через множественные запросы к /files и /read
        """
        print("\n" + "=" * 60)
        print("ТЕСТ 2: Нагрузка через реальные запросы")
        print("=" * 60)
        
        try:
            self._start_containers()
            
            # Создаем тестовые файлы разного размера
            print("   📄 Создание тестовых файлов...")
            self._create_test_file("small.txt", "Small content")
            self._create_test_file("medium.txt", "Medium content " * 1000)  # ~14 KB
            self._create_test_file("large.txt", "Large content " * 100000)  # ~1.4 MB
            
            time.sleep(1)
            
            # Статистика до нагрузки
            print("\n   📊 Память до нагрузки:")
            stats_before = {
                "python-app": self._get_container_stats("python-app"),
                "file-reader": self._get_container_stats("file-reader")
            }
            for name, s in stats_before.items():
                print(f"      {name}: {s['memory_usage']}")
            
            # Запускаем нагрузку
            print(f"\n   🔄 Запуск 50 запросов к разным эндпоинтам...")
            
            def make_requests():
                """Выполняет серию запросов"""
                success = 0
                urls = [
                    f"{READER_URL}/files",
                    f"{READER_URL}/read/small.txt",
                    f"{READER_URL}/read/medium.txt",
                    f"{READER_URL}/read/large.txt",
                    f"{READER_URL}/health",
                    f"{APP_URL}/health",
                    f"{APP_URL}/",
                ]
                
                for url in urls * 7:  # ~50 запросов
                    try:
                        response = requests.get(url, timeout=5)
                        if response.status_code == 200:
                            success += 1
                    except:
                        pass
                    time.sleep(0.05)
                
                return success
            
            # Запускаем в несколько потоков
            results = []
            with ThreadPoolExecutor(max_workers=5) as executor:
                futures = [executor.submit(make_requests) for _ in range(5)]
                for future in futures:
                    results.append(future.result())
            
            total_success = sum(results)
            print(f"   ✅ Успешных запросов: {total_success}/~250")
            
            # Статистика после нагрузки
            time.sleep(2)
            print("\n   📊 Память после нагрузки:")
            stats_after = {
                "python-app": self._get_container_stats("python-app"),
                "file-reader": self._get_container_stats("file-reader")
            }
            for name, s in stats_after.items():
                print(f"      {name}: {s['memory_usage']}")
            
            # Проверяем что контейнеры не перезапустились
            for container in ["python-app", "file-reader"]:
                restarted = self._check_container_restarted(container)
                assert not restarted, f"{container} был перезапущен!"
                print(f"   ✅ {container} не перезапускался")
            
            # Проверяем что сервисы отвечают
            assert requests.get(f"{APP_URL}/health", timeout=5).status_code == 200
            assert requests.get(f"{READER_URL}/files", timeout=5).status_code == 200
            print("   ✅ Сервисы продолжают отвечать")
            
        finally:
            self._stop_containers()

    # ============ ТЕСТ 3: Проверка стабильности при длительной работе ============
    def test_03_long_running_stability(self):
        """
        Тест 3: Проверка стабильности при длительной работе
        """
        print("\n" + "=" * 60)
        print("ТЕСТ 3: Стабильность при длительной работе")
        print("=" * 60)
        
        try:
            self._start_containers()
            
            print("   🔄 Выполнение запросов в течение 10 секунд...")
            
            success_count = 0
            total_requests = 0
            
            start_time = time.time()
            while time.time() - start_time < 10:
                try:
                    # Чередуем запросы
                    if total_requests % 3 == 0:
                        response = requests.get(f"{READER_URL}/files", timeout=3)
                    elif total_requests % 3 == 1:
                        response = requests.get(f"{APP_URL}/health", timeout=3)
                    else:
                        response = requests.get(f"{READER_URL}/health", timeout=3)
                    
                    if response.status_code == 200:
                        success_count += 1
                except:
                    pass
                
                total_requests += 1
                time.sleep(0.1)
            
            success_rate = (success_count / total_requests) * 100 if total_requests > 0 else 0
            print(f"   📊 Успешных запросов: {success_count}/{total_requests} ({success_rate:.1f}%)")
            
            assert success_rate >= 95, f"Низкая успешность: {success_rate:.1f}%"
            print("   ✅ Стабильность подтверждена")
            
            # Финальный статус
            print("\n   📦 Финальный статус контейнеров:")
            for container in ["python-app", "file-reader"]:
                status = self._get_container_status(container)
                print(f"      {container}: {status}")
                assert "Up" in status, f"{container} не работает"
            
        finally:
            self._stop_containers()

    # ============ ТЕСТ 4: Проверка восстановления после пиковой нагрузки ============
    def test_04_recovery_after_peak_load(self):
        """
        Тест 4: Проверка восстановления после пиковой нагрузки
        """
        print("\n" + "=" * 60)
        print("ТЕСТ 4: Восстановление после пиковой нагрузки")
        print("=" * 60)
        
        try:
            self._start_containers()
            
            # Создаем большой файл
            print("   📄 Создание большого файла (5 MB)...")
            large_content = "X" * (5 * 1024 * 1024)  # 5 MB
            self._create_test_file("huge.txt", large_content)
            time.sleep(1)
            
            # Пиковая нагрузка - много запросов к большому файлу
            print("   🔄 Пиковая нагрузка: 20 запросов к большому файлу...")
            
            def request_large_file():
                try:
                    response = requests.get(f"{READER_URL}/read/huge.txt", timeout=10)
                    return response.status_code == 200
                except:
                    return False
            
            with ThreadPoolExecutor(max_workers=10) as executor:
                futures = [executor.submit(request_large_file) for _ in range(20)]
                results = [f.result() for f in futures]
            
            peak_success = sum(results)
            print(f"   📊 Успешно при пиковой нагрузке: {peak_success}/20")
            
            # Ждем восстановления
            print("   ⏳ Ожидание восстановления...")
            time.sleep(3)
            
            # Проверяем восстановление
            print("   🔍 Проверка восстановления...")
            recovery_success = 0
            for _ in range(10):
                try:
                    response = requests.get(f"{READER_URL}/files", timeout=3)
                    if response.status_code == 200:
                        recovery_success += 1
                except:
                    pass
                time.sleep(0.5)
            
            print(f"   📊 Восстановление: {recovery_success}/10 запросов успешны")
            assert recovery_success >= 8, "Сервис не восстановился после нагрузки"
            print("   ✅ Сервис восстановился")
            
            # Проверяем что контейнеры не перезапустились
            for container in ["python-app", "file-reader"]:
                restarted = self._check_container_restarted(container)
                assert not restarted, f"{container} был перезапущен OOM killer!"
                print(f"   ✅ {container} не был убит OOM killer")
            
        finally:
            self._stop_containers()


# ============ ЗАПУСК ТЕСТОВ ============
if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s", "--tb=short"])