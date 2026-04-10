# Prompt Log
## Задание 1, средняя сложность: Написать Dockerfile для Python-приложения.
### Промпт 1
**Инструмент:** DeepSeek
**Промпт:** "Напиши Dockerfile для Python FastAPI приложения.
Требования:
1. Базовый образ: python:3.11-slim
2. Установить зависимости из requirements.txt
3. Скопировать код в /app
4. Запустить сервер командой: uvicorn main:app --host 0.0.0.0 --port 8000
Файл: python-app/Dockerfile"
**Результат:**Скрипт Dockerfile
### Промпт 2
**Инструмент:** DeepSeek
**Промпт:** "Напиши FastAPI приложение для Python.
Эндпоинты:
1. GET / → возвращает {"message": "Hello World"}
2. GET /health → возвращает {"status": "ok"}
Файл: python-app/main.py"
**Результат:** Сервер запускается, работают все эндпоинты
### Промпт 3
**Инструмент:** DeepSeek
**Промпт:** "Напиши pytest тесты для FastAPI приложения.Файл: python-app/tests/test_api.py
Тесты:
1. test_read_root — GET / → статус 200, {"message": "Hello World"}
2. test_health — GET /health → статус 200, {"status": "ok"}
3. test_invalid_endpoint — GET /invalid → статус 404
4. test_root_method_not_allowed — POST / → статус 405
5. test_health_method_not_allowed — PUT /health → статус 405
6. test_root_response_content_type — GET / → Content-Type содержит application/json
7. test_health_response_content_type — GET /health → Content-Type содержит application/json
8. test_root_response_structure — GET / → ответ содержит ключ 'message' (строка)
9. test_health_response_structure — GET /health → ответ содержит ключ 'status' со значением 'ok'
10. test_multiple_requests — 10 запросов GET / → все успешны с правильным ответом
Используй requests библиотеку.
BASE_URL = "http://localhost:8000"
Запуск: pytest python-app/tests/ -v"
**Результат:** Тесты успешно проходят
### Промпт 4
**Инструмент:** DeepSeek
**Промпт:** "Напиши bash скрипт и powershell скрипт для проверки Docker образа FastAPI приложения. Требования к скриптам: Функциональность (одинаковая для обоих скриптов): 1. Собирает Docker образ: `docker build -t fastapi-test ./python-app` 2. Запускает контейнер: `docker run -d -p 8001:8000 --name test-container fastapi-test` 3. Ждёт 3 секунды для инициализации сервера 4. Проверяет эндпоинт `GET /`: - Статус ответа должен быть 200 - Тело ответа должно содержать "Hello World" 5. Проверяет эндпоинт `GET /health`: - Статус ответа должен быть 200 - Тело ответа должно содержать "ok" 6. Выводит последние 10 строк логов контейнера 7. Выполняет автоматическую очистку (останавливает и удаляет контейнер) при любом завершении скрипта 8. При возникновении ошибки на любом этапе — выводит информацию об ошибке и завершает выполнение с кодом 1"
**Результат:** Тесты успешно проходят
### Итого
- Количество промптов: 4
- Что пришлось исправлять вручную: ничего
- Время: ~120 мин
---
## Задание 7, средняя сложность: Использовать volume для обмена данными между контейнерами.
### Промпт 1
**Инструмент:** DeepSeek
**Промпт:** "Напиши Dockerfile для file-reader. Файл: file-reader/Dockerfile. Требования: 1. Базовый образ: python:3.11-slim 2. Установить fastapi и uvicorn 3. Скопировать main.py 4. Создать папку /data 5. Запуск: uvicorn main:app --host 0.0.0.0 --port 8001"
**Результат:**Скрипт Dockerfile
### Промпт 2
**Инструмент:** DeepSeek
**Промпт:** "Создай FastAPI приложение file-reader/main.py для работы с файлами в /data/.
Эндпоинты:
- GET / — информация о сервисе
- GET /health — статус директории /data/
- GET /files — список файлов
- GET /read/{filename} — содержимое файла
Обработка ошибок: 404 (нет файла), 403 (нет прав), 400 (это папка), 500 (ошибка сервера).
Поддержка UTF-8 и бинарных файлов с fallback.
Режим отладки: порт 8001"
**Результат:**Сервер создается, эндпоинты работают
### Промпт 3
**Инструмент:** DeepSeek
**Промпт:** "Напиши 8-10 тестов для FastAPI приложения file-reader.
Приложение имеет следующие эндпоинты:
- GET / — информация о сервисе
- GET /health — статус директории /data/
- GET /files — список файлов в /data/
- GET /read/{filename} — чтение содержимого файла
Требования к тестам:
1. Использовать pytest и TestClient из FastAPI
2. Создать временную тестовую директорию (чтобы не влиять на реальные файлы)
3. Покрыть все основные сценарии:
   - Успешные запросы
   - Ошибки (404, 400)
   - Работу с файлами разных типов (пустые, UTF-8, русский текст)
   - Проверку структуры ответов
4. Использовать фикстуры для настройки и очистки
5. Добавить комментарии к каждому тесту
Формат: Python файл с тестами или PowerShell скрипт для ручного тестирования."
**Результат:**Тесты все работают
### Промпт 4
**Инструмент:** DeepSeek
**Промпт:** "Напиши интеграционные тесты для Docker контейнера file-reader API.Требования к тестам:
1. Автоматическая сборка Docker образа из file-reader/Dockerfile
2. Запуск контейнера на порту 8001 с монтированием папки ./data:/data
3. Проверка всех эндпоинтов API:
   - GET / - информация о сервисе
   - GET /health - статус сервиса
   - GET /files - список файлов
   - GET /read/{filename} - чтение файла
4. Тестирование работы с файлами:
   - Создание тестового файла на хосте и чтение через API
   - Создание файла в контейнере и проверка его появления на хосте
   - Сохранность файлов после перезапуска контейнера
5. Проверка обработки ошибок (404 для несуществующих файлов)
6. Автоматическая очистка ресурсов после тестов
Языки реализации:
- Bash для Linux/macOS/WSL
- PowerShell для Windows
Скрипты должны:
- Создавать папку ./data если её нет
- Использовать существующую папку ./data если она есть
- Возвращать exit code 1 при ошибках"
**Результат:**Тесты все работают
### Промпт 5
**Инструмент:** DeepSeek
**Промпт:** "Напиши docker-compose.yml для запуска двух контейнеров с общим volume. Файл: docker-compose.yml
Требования:
1. Сервис app (python-app):
   - Сборка из ./python-app
   - Порт 8000:8000
   - Volume: ./data:/data
2. Сервис file-reader:
   - Сборка из ./file-reader
   - Порт 8001:8001
   - Volume: ./data:/data (тот же самый)
Оба контейнера используют общую папку ./data на хост-машине."
**Результат:**2 контейнера запускаются, данными могут обмениваться
### Промпт 6
**Инструмент:** DeepSeek
**Промпт:** "Напиши тесты для проверки общего режима работы двух контейнеров. Файл: tests/test_shared_mode.py
Тесты:
1. test_both_containers_run_simultaneously
   - Запустить docker-compose up -d
   - Проверить, что оба контейнера запущены (docker ps)
   - Проверить, что python-app отвечает на /health
   - Проверить, что file-reader отвечает на /files
   - Остановить контейнеры

2. test_data_sharing_between_containers
   - Запустить контейнеры
   - Создать файл через Python в папке ./data (или через POST /write)
   - Через file-reader (GET /read) проверить, что файл виден
   - Через file-reader (GET /files) проверить, что файл в списке
   - Остановить контейнеры

3. test_data_persistence_after_restart
   - Запустить контейнеры
   - Создать файл test.txt в ./data
   - Выполнить docker-compose down
   - Снова запустить docker-compose up -d
   - Проверить, что файл test.txt всё ещё доступен через file-reader
   - Остановить контейнеры

4. test_concurrent_read_write
   - Запустить контейнеры
   - В 3 потоках писать файлы (file1.txt, file2.txt, file3.txt)
   - В 3 потоках читать эти файлы через file-reader
   - Проверить, что все операции успешны и данные корректны
   - Остановить контейнеры

5. test_container_independence
   - Запустить контейнеры
   - Остановить только python-app (docker stop)
   - Проверить, что file-reader продолжает работать (GET /files)
   - Запустить python-app снова (docker start)
   - Проверить, что оба работают
   - Остановить всё

6. test_volume_mount_correctness
   - Запустить контейнеры
   - Создать файл в ./data через хост (os.makedirs, open)
   - Проверить, что file-reader видит этот файл
   - Проверить, что python-app видит этот файл (если есть эндпоинт)
   - Остановить контейнеры
Использовать: subprocess, requests, pytest, os, time, threading, docker"
**Результат:**Все тесты проходят успешно.
### Итого
- Количество промптов: 6
- Что пришлось исправлять вручную: ничего
- Время: ~180 мин
---
## Задание 9, средняя сложность: Ограничить ресурсы (CPU, память) для контейнеров.
### Промпт 1
**Инструмент:** DeepSeek
**Промпт:** "Обнови файл docker-compose.yml. Добавь ограничения ресурсов для обоих контейнеров (python-app и file-reader):
1. Для каждого контейнера добавь секцию `deploy`:
   - CPU: не более 0.5 ядра (cpus: '0.5')
   - Память: не более 256 MB (memory: 256M)
   - Swap: отключить (memory_swap: 0) (опционально)
2. Добавь healthcheck для каждого контейнера:
   - python-app: curl -f http://localhost:8000/health
   - file-reader: curl -f http://localhost:8001/files
Сделай то же самое для file-reader (порт 8001, эндпоинт /files).
Остальные настройки (ports, volumes) оставить без изменений."
**Результат:**Добавлено ограничение ресурсов в docker-compose.yml.
### Промпт 2
**Инструмент:** DeepSeek
**Промпт:** "Напиши тест для проверки ограничений ресурсов контейнеров. Файл: tests/test_resource_limits.py
Тест должен:
1. Запустить docker-compose up -d
2. Получить статистику через `docker stats --no-stream --format "{{.CPUPerc}} {{.MemUsage}}"`
3. Проверить, что CPU не превышает 50% (0.5 ядра)
4. Проверить, что память не превышает 256 MB
5. Выполнить нагрузочный тест (10 параллельных запросов к /health и /files)
6. Снова проверить статистику, что ограничения соблюдаются
7. Остановить контейнеры
Использовать: subprocess, requests, threading, pytest, time"
**Результат:**Тесты выполняются успешно.
### Промпт 3
**Инструмент:** DeepSeek
**Промпт:** "Напиши тесты для проверки ограничений памяти Docker контейнеров python-app (порт 8000) и file-reader (порт 8001) с лимитом 256MB. Файл: tests/test_memory_limit.py
Реализовать 4 теста:
1. Проверка памяти в покое
2. Нагрузка через ~250 запросов к /files, /read, /health в 5 потоков
3. Стабильность при 10-секундной серии запросов (успешность >=95%)
4. Восстановление после пиковой нагрузки (20 запросов к файлу 5MB)
Использовать: pytest, subprocess, requests, ThreadPoolExecutor. Проверять RestartCount и статус контейнеров. Только существующие эндпоинты: /, /health, /files, /read/{filename}."
**Результат:**Тесты выполняются успешно.
### Итого
- Количество промптов: 3
- Что пришлось исправлять вручную: ничего
- Время: ~30 мин
---
## Задание 1, повышенная сложность: Собрать Go-приложение с поддержкой статической компиляции и запустить в scratch-образе.
### Промпт 1
**Инструмент:** DeepSeek
**Промпт:** "Напиши простое HTTP сервер на Go.Файл: go-app/main.go
Требования:
1. 2 эндпоинта:
   - GET /ping → возвращает {"message": "pong"}
   - GET /health → возвращает {"status": "ok"}
2. Сервер на порту 8080
3. Максимально просто, без лишних зависимостей
Использовать только стандартную библиотеку (net/http)."
**Результат:**Сервер запускается, энжпоинты все работают.
### Промпт 2
**Инструмент:** DeepSeek
**Промпт:** "Напиши Dockerfile для Go приложения с multi-stage сборкой и scratch образом. Файл: go-app/Dockerfile
Требования:
1. Stage 1 (builder):
   - Образ: golang:1.21-alpine
   - Скопировать main.go и go.mod
   - Собрать бинарник: CGO_ENABLED=0 GOOS=linux go build -ldflags="-s -w" -o app main.go
2. Stage 2 (final):
   - Образ: scratch (пустой)
   - Скопировать бинарник из builder
   - Экспорт порта 8080
   - Запуск: ./app
Образ должен быть минимального размера (< 10 MB)."
**Результат:**Dockerfile собирается, сервер запускается.
### Промпт 3
**Инструмент:** DeepSeek
**Промпт:** "Напиши unit-тесты для Go сервера для двух HTTP-обработчиков:
1. TestPing — GET /ping → статус 200, {"message": "pong"}
2. TestHealth — GET /health → статус 200, {"status": "ok"}
Для каждого обработчика напиши:
   - Базовый позитивный тест (проверка статуса, Content-Type, тела ответа).
   - Тест с неподдерживаемым методом (POST для /ping, PUT для /health) — покажи, что текущая реализация обработчиков это пропускает, и отметь это в комментарии.
   - Тест с query-параметрами и фрагментами URL, чтобы убедиться, что они игнорируются.
   - Тест структуры JSON ответа (проверка количества полей и их типов).
Использовать httptest.NewRecorder()
Файл: go-app/main_test.go"
**Результат:**Тесты все проходят успешно.
### Промпт 4
**Инструмент:** DeepSeek
**Промпт:** "Напиши два скрипта для проверки scratch образа Docker с Go приложением.
1. Bash скрипт
Файл: go-app/test_scratch.sh
Тесты:
1. Сборка: docker build -t go-scratch -f go-app/Dockerfile go-app/
2. Вывести размер образа
3. Запуск: docker run -d -p 8081:8080 --name go-test go-scratch
4. curl /ping → должен быть "pong"
5. curl /health → должен быть "ok"
6. docker exec go-test sh → ожидается ошибка "not found"
7. Остановка и удаление контейнера
2. PowerShell скрипт
Файл: go-app/test_scratch.ps1
Требования:
- Очистка в начале: docker stop/rm go-test 2>$null
Тесты:
1. Сборка: docker build -t go-scratch -f go-app/Dockerfile go-app/, при ошибке exit 1
2. Вывести размер образа
3. Запуск: docker run -d -p 8081:8080 --name go-test go-scratch, sleep 2
4. /ping через Invoke-RestMethod → message = "pong"
5. /health через Invoke-RestMethod → status = "ok"
6. docker exec go-test sh 2>&1 | Select-String "not found"
7. Остановка и удаление контейнера"
**Результат:**Тесты все проходят успешно.
### Итого
- Количество промптов: 4
- Что пришлось исправлять вручную: ничего
- Время: ~50 мин
---
## Задание 7, повышенная сложность: Создать multi-stage сборку для Python-приложения с Rust-расширением.
### Промпт 1
**Инструмент:** DeepSeek
**Промпт:** "Напиши Rust модуль на PyO3 с функцией sum_squares.
Файл: py-rust-app/src/lib.rs
Требования:
1. Функция sum_squares(numbers: Vec<i64>) -> i64
2. Вычисляет сумму квадратов чисел
3. Пример: sum_squares([1,2,3]) → 14
4. Добавь unit-тесты прямо в lib.rs:
   - test_sum_squares_basic
   - test_sum_squares_empty
   - test_sum_squares_negative
5. Использовать pyo3 = "0.23""
**Результат:**Rust модуль запускается, тесты проходят успешно.
### Промпт 2
**Инструмент:** DeepSeek
**Промпт:** "Создай pyproject.toml для сборки Rust модуля через maturin. Файл: py-rust-app/pyproject.toml
Содержимое:
- [build-system] с requires = ["maturin>=1.0,<2.0"] и build-backend = "maturin"
- [project] с name = "py-rust-app", version = "0.1.0", requires-python = ">=3.8"
- [tool.maturin] с module-name = "py_rust_app" и manifest-path = "Cargo.toml""
**Результат:**Модуль через maturin собриается.
### Промпт 3
**Инструмент:** DeepSeek
**Промпт:** "Напиши FastAPI приложение, которое использует Rust модуль. Файл: py-rust-app/python/main.py
Требования:
1. Импортировать Rust модуль: from rust_math import sum_squares
2. Эндпоинт POST /calculate
   - Принимает JSON: {"numbers": [1,2,3]}
   - Возвращает: {"sum_squares": 14}
3. Эндпоинт GET /health → {"status": "ok"}"
**Результат:**Все запускается, эндпоинты работают.
### Промпт 4
**Инструмент:** DeepSeek
**Промпт:** "Напиши Dockerfile с multi-stage сборкой.
Файл: py-rust-app/Dockerfile
Этапы:
1. builder-rust: собирает Rust модуль в .whl
2. builder-python: устанавливает .whl и зависимости
3. final: копирует код и модули, запускает uvicorn
Подробности:
- Rust образ: rust:1.85
- Python образ: python:3.11-slim
- Установка maturin: cargo install maturin
- Сборка: maturin build --release
- Копирование .whl из /target/wheels/
- Установка: pip install *.whl
- Копирование python/main.py
- Запуск: uvicorn main:app --host 0.0.0.0 --port 8000"
**Результат:**Docker собирается и запускается, эндпоинты выполняются.
### Промпт 5
**Инструмент:** DeepSeek
**Промпт:** "Напиши pytest тесты для FastAPI приложения с Rust модулем. Файл: py-rust-app/tests/test_api.py
Эндпоинты:
- GET /health → {"status": "ok"}
- POST /calculate → принимает {"numbers": [int]} → возвращает {"sum_squares": int}
Тесты для /health:
- статус 200
- правильный JSON
- Content-Type: application/json
Тесты для /calculate:
- валидные данные: [1,2,3] → 14, пустой массив → 0, один элемент, отрицательные числа
- невалидные данные: отсутствует поле "numbers", не массив, строка в массиве, float вместо int
- проверка Content-Type
Дополнительно:
- тесты времени ответа (< 50ms для /health, < 100ms для /calculate)
- фикстура для проверки что сервер запущен перед тестами
Использовать requests, pytest."
**Результат:**Все тесты успешно проходят. 