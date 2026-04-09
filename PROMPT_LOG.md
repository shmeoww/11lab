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