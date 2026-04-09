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