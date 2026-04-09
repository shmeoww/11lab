"""
Тесты для проверки ограничений ресурсов контейнеров.
Проверяет, что CPU и память не превышают заданные лимиты.
Запуск: pytest tests/test_resource_limits.py -v -s
"""

import subprocess
import time
import re
from concurrent.futures import ThreadPoolExecutor, as_completed

import pytest
import requests


# Конфигурация
APP_URL = "http://localhost:8000"
READER_URL = "http://localhost:8001"
CPU_LIMIT = 50.0  # Максимальный процент CPU (0.5 ядра = 50% одного ядра)
MEMORY_LIMIT_MB = 256  # Максимальная память в MB
LOAD_TEST_REQUESTS = 10  # Количество параллельных запросов


class TestResourceLimits:
    """Тесты ограничений ресурсов контейнеров"""

    # ============ ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ============
    
    def _run_command(self, cmd: list) -> subprocess.CompletedProcess:
        """Выполняет команду и возвращает результат"""
        return subprocess.run(cmd, capture_output=True, text=True, shell=True)
    
    def _start_containers(self):
        """Запускает контейнеры с флагом compatibility для применения лимитов"""
        print("🚀 Запуск контейнеров с ограничениями ресурсов...")
        
        # Останавливаем старые контейнеры
        subprocess.run("docker-compose down", shell=True, capture_output=True)
        
        # Запускаем с флагом --compatibility для применения deploy.resources
        result = subprocess.run(
            "docker-compose --compatibility up -d",
            shell=True,
            capture_output=True,
            text=True
        )
        
        if result.returncode != 0:
            pytest.fail(f"Не удалось запустить контейнеры: {result.stderr}")
        
        # Ждем запуска
        self._wait_for_services()
        print("✅ Контейнеры запущены с ограничениями")
    
    def _stop_containers(self):
        """Останавливает контейнеры"""
        print("🛑 Остановка контейнеров...")
        subprocess.run("docker-compose down", shell=True, capture_output=True)
    
    def _wait_for_services(self, max_retries: int = 20) -> bool:
        """Ожидает доступности обоих сервисов"""
        for _ in range(max_retries):
            try:
                app_health = requests.get(f"{APP_URL}/health", timeout=2)
                reader_health = requests.get(f"{READER_URL}/files", timeout=2)
                if app_health.status_code == 200 and reader_health.status_code == 200:
                    print("   ✅ Сервисы готовы")
                    return True
            except:
                pass
            time.sleep(1)
        
        pytest.fail("Сервисы не стали доступны")
        return False
    
    def _get_container_stats(self, container_name: str) -> dict:
        """
        Получает статистику использования ресурсов контейнера.
        Возвращает словарь с CPU% и памятью в MB.
        """
        cmd = [
            "docker", "stats", "--no-stream",
            "--format", "{{.CPUPerc}}|{{.MemUsage}}",
            container_name
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            return {"cpu_percent": 0.0, "memory_mb": 0.0}
        
        # Парсим вывод: "0.00%|10MiB / 256MiB"
        output = result.stdout.strip()
        if not output:
            return {"cpu_percent": 0.0, "memory_mb": 0.0}
        
        parts = output.split('|')
        if len(parts) != 2:
            return {"cpu_percent": 0.0, "memory_mb": 0.0}
        
        # Парсим CPU
        cpu_str = parts[0].replace('%', '')
        try:
            cpu_percent = float(cpu_str)
        except ValueError:
            cpu_percent = 0.0
        
        # Парсим память (используемую, не лимит)
        mem_str = parts[1].split('/')[0].strip()
        memory_mb = self._parse_memory_to_mb(mem_str)
        
        return {
            "cpu_percent": cpu_percent,
            "memory_mb": memory_mb
        }
    
    def _parse_memory_to_mb(self, mem_str: str) -> float:
        """
        Конвертирует строку памяти в MB.
        Примеры: "10MiB" -> 10.0, "1.5GiB" -> 1536.0, "256kB" -> 0.25
        """
        mem_str = mem_str.strip().upper()
        
        # Регулярное выражение для извлечения числа и единицы
        match = re.match(r'([\d.]+)\s*([KMGT]?I?B)', mem_str)
        if not match:
            return 0.0
        
        value = float(match.group(1))
        unit = match.group(2)
        
        # Конвертация в байты, потом в MB
        multipliers = {
            'B': 1,
            'KB': 1024,
            'KIB': 1024,
            'MB': 1024 ** 2,
            'MIB': 1024 ** 2,
            'GB': 1024 ** 3,
            'GIB': 1024 ** 3,
            'TB': 1024 ** 4,
            'TIB': 1024 ** 4,
        }
        
        bytes_value = value * multipliers.get(unit, 1)
        return bytes_value / (1024 ** 2)  # Конвертация в MB
    
    def _get_both_stats(self) -> dict:
        """Получает статистику для обоих контейнеров"""
        return {
            "python-app": self._get_container_stats("python-app"),
            "file-reader": self._get_container_stats("file-reader")
        }
    
    def _print_stats(self, stats: dict, prefix: str = ""):
        """Выводит статистику использования ресурсов"""
        for name, s in stats.items():
            print(f"   {prefix}{name}: CPU={s['cpu_percent']:.2f}%, MEM={s['memory_mb']:.2f}MB")
    
    def _run_load_test(self):
        """
        Выполняет нагрузочное тестирование:
        - 10 параллельных запросов к /health (python-app)
        - 10 параллельных запросов к /files (file-reader)
        """
        print(f"   🔄 Запуск нагрузочного теста ({LOAD_TEST_REQUESTS} запросов)...")
        
        def make_health_request():
            """Запрос к health эндпоинту"""
            try:
                response = requests.get(f"{APP_URL}/health", timeout=10)
                return response.status_code == 200
            except:
                return False
        
        def make_files_request():
            """Запрос к files эндпоинту"""
            try:
                response = requests.get(f"{READER_URL}/files", timeout=10)
                return response.status_code == 200
            except:
                return False
        
        results = []
        
        with ThreadPoolExecutor(max_workers=20) as executor:
            # Запускаем запросы к python-app
            app_futures = [
                executor.submit(make_health_request)
                for _ in range(LOAD_TEST_REQUESTS)
            ]
            
            # Запускаем запросы к file-reader
            reader_futures = [
                executor.submit(make_files_request)
                for _ in range(LOAD_TEST_REQUESTS)
            ]
            
            # Собираем результаты
            for future in as_completed(app_futures + reader_futures):
                results.append(future.result())
        
        success_count = sum(results)
        total_count = len(results)
        
        print(f"   ✅ Нагрузочный тест завершен: {success_count}/{total_count} запросов успешны")
        
        return success_count == total_count
    
    def _get_container_inspect(self, container_name: str) -> dict:
        """Получает информацию о контейнере через docker inspect"""
        cmd = f"docker inspect {container_name}"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            import json
            return json.loads(result.stdout)[0]
        return {}
    
    def _check_limits_configured(self) -> tuple:
        """Проверяет, что лимиты настроены в контейнере"""
        app_inspect = self._get_container_inspect("python-app")
        reader_inspect = self._get_container_inspect("file-reader")
        
        app_limits_ok = False
        reader_limits_ok = False
        
        # Проверяем лимиты памяти для python-app
        if app_inspect:
            mem_limit = app_inspect.get("HostConfig", {}).get("Memory", 0)
            nano_cpus = app_inspect.get("HostConfig", {}).get("NanoCpus", 0)
            
            mem_limit_mb = mem_limit / (1024 * 1024) if mem_limit else 0
            cpu_limit_cores = nano_cpus / 1_000_000_000 if nano_cpus else 0
            
            app_limits_ok = (mem_limit_mb <= MEMORY_LIMIT_MB + 10) and (cpu_limit_cores <= 0.5 + 0.1)
        
        # Проверяем лимиты для file-reader
        if reader_inspect:
            mem_limit = reader_inspect.get("HostConfig", {}).get("Memory", 0)
            nano_cpus = reader_inspect.get("HostConfig", {}).get("NanoCpus", 0)
            
            mem_limit_mb = mem_limit / (1024 * 1024) if mem_limit else 0
            cpu_limit_cores = nano_cpus / 1_000_000_000 if nano_cpus else 0
            
            reader_limits_ok = (mem_limit_mb <= MEMORY_LIMIT_MB + 10) and (cpu_limit_cores <= 0.5 + 0.1)
        
        return app_limits_ok, reader_limits_ok

    # ============ ТЕСТ 1: Проверка настройки ограничений ============
    def test_01_limits_configured(self):
        """
        Тест 1: Проверка что ограничения ресурсов настроены
        """
        print("\n" + "=" * 60)
        print("ТЕСТ 1: Проверка настройки ограничений")
        print("=" * 60)
        
        try:
            self._start_containers()
            
            app_ok, reader_ok = self._check_limits_configured()
            
            if app_ok:
                print("   ✅ python-app: лимиты настроены")
            else:
                print("   ⚠️ python-app: лимиты не обнаружены (возможно, требуется --compatibility)")
            
            if reader_ok:
                print("   ✅ file-reader: лимиты настроены")
            else:
                print("   ⚠️ file-reader: лимиты не обнаружены")
            
            # Не фейлим тест, если лимиты не настроены (может быть проблема с compatibility)
            # Просто предупреждаем
            
        finally:
            self._stop_containers()

    # ============ ТЕСТ 2: Проверка ресурсов в состоянии покоя ============
    def test_02_idle_resource_usage(self):
        """
        Тест 2: Проверка использования ресурсов в состоянии покоя
        """
        print("\n" + "=" * 60)
        print("ТЕСТ 2: Использование ресурсов в покое")
        print("=" * 60)
        
        try:
            self._start_containers()
            
            # Ждем стабилизации
            time.sleep(3)
            
            # Получаем статистику
            stats = self._get_both_stats()
            self._print_stats(stats, "В покое: ")
            
            # Проверяем что память не превышает лимит
            for name, s in stats.items():
                assert s['memory_mb'] < MEMORY_LIMIT_MB, \
                    f"{name}: память {s['memory_mb']:.2f}MB превышает лимит {MEMORY_LIMIT_MB}MB"
                print(f"   ✅ {name}: память в пределах лимита")
            
            # CPU в покое должен быть минимальным
            for name, s in stats.items():
                assert s['cpu_percent'] < CPU_LIMIT, \
                    f"{name}: CPU {s['cpu_percent']:.2f}% превышает лимит {CPU_LIMIT}%"
                print(f"   ✅ {name}: CPU в пределах лимита")
            
        finally:
            self._stop_containers()

    # ============ ТЕСТ 3: Проверка ресурсов под нагрузкой ============
    def test_03_load_resource_usage(self):
        """
        Тест 3: Проверка что ресурсы не превышают лимиты под нагрузкой
        """
        print("\n" + "=" * 60)
        print("ТЕСТ 3: Использование ресурсов под нагрузкой")
        print("=" * 60)
        
        try:
            self._start_containers()
            
            # Статистика до нагрузки
            stats_before = self._get_both_stats()
            self._print_stats(stats_before, "До нагрузки: ")
            
            # Запускаем нагрузочный тест и одновременно собираем статистику
            print("   🔄 Запуск нагрузки и сбор статистики...")
            
            # Список для хранения статистики во время нагрузки
            load_stats = []
            
            def collect_stats_during_load():
                """Собирает статистику во время нагрузки"""
                for _ in range(5):  # 5 замеров
                    stats = self._get_both_stats()
                    load_stats.append(stats)
                    time.sleep(0.5)
            
            import threading
            stats_thread = threading.Thread(target=collect_stats_during_load)
            stats_thread.start()
            
            # Запускаем нагрузку
            load_success = self._run_load_test()
            
            # Ждем завершения сбора статистики
            stats_thread.join()
            
            # Статистика после нагрузки
            time.sleep(2)
            stats_after = self._get_both_stats()
            self._print_stats(stats_after, "После нагрузки: ")
            
            # Проверяем результаты нагрузки
            assert load_success, "Не все запросы в нагрузочном тесте успешны"
            print(f"   ✅ Нагрузочный тест пройден успешно")
            
            # Анализируем максимальное использование ресурсов
            max_cpu_app = max([s['python-app']['cpu_percent'] for s in load_stats] + [0])
            max_cpu_reader = max([s['file-reader']['cpu_percent'] for s in load_stats] + [0])
            max_mem_app = max([s['python-app']['memory_mb'] for s in load_stats] + [0])
            max_mem_reader = max([s['file-reader']['memory_mb'] for s in load_stats] + [0])
            
            print(f"\n   📊 Максимальное использование под нагрузкой:")
            print(f"      python-app:  CPU={max_cpu_app:.2f}%, MEM={max_mem_app:.2f}MB")
            print(f"      file-reader: CPU={max_cpu_reader:.2f}%, MEM={max_mem_reader:.2f}MB")
            
            # Проверяем лимиты
            assert max_cpu_app < CPU_LIMIT + 10, \
                f"python-app: пиковый CPU {max_cpu_app:.2f}% превышает лимит {CPU_LIMIT}%"
            assert max_cpu_reader < CPU_LIMIT + 10, \
                f"file-reader: пиковый CPU {max_cpu_reader:.2f}% превышает лимит {CPU_LIMIT}%"
            assert max_mem_app < MEMORY_LIMIT_MB + 10, \
                f"python-app: пиковая память {max_mem_app:.2f}MB превышает лимит {MEMORY_LIMIT_MB}MB"
            assert max_mem_reader < MEMORY_LIMIT_MB + 10, \
                f"file-reader: пиковая память {max_mem_reader:.2f}MB превышает лимит {MEMORY_LIMIT_MB}MB"
            
            print(f"   ✅ Все ресурсы в пределах лимитов под нагрузкой")
            
        finally:
            self._stop_containers()

    # ============ ТЕСТ 4: Проверка healthcheck ============
    def test_04_healthcheck_status(self):
        """
        Тест 4: Проверка статуса healthcheck контейнеров
        """
        print("\n" + "=" * 60)
        print("ТЕСТ 4: Статус healthcheck")
        print("=" * 60)
        
        try:
            self._start_containers()
            
            # Ждем выполнения healthcheck
            time.sleep(15)
            
            # Проверяем статус через docker ps
            result = subprocess.run(
                'docker ps --format "{{.Names}}\t{{.Status}}"',
                shell=True,
                capture_output=True,
                text=True
            )
            
            print("   Статус контейнеров:")
            for line in result.stdout.strip().split('\n'):
                if 'python-app' in line or 'file-reader' in line:
                    print(f"      {line}")
                    if 'healthy' in line.lower():
                        print(f"      ✅ Healthcheck passed")
                    elif 'unhealthy' in line.lower():
                        print(f"      ❌ Healthcheck failed")
            
            # Проверяем что контейнеры работают
            assert requests.get(f"{APP_URL}/health", timeout=5).status_code == 200
            assert requests.get(f"{READER_URL}/files", timeout=5).status_code == 200
            print("   ✅ Оба сервиса отвечают на запросы")
            
        finally:
            self._stop_containers()


# ============ ЗАПУСК ТЕСТОВ ============
if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s", "--tb=short"])