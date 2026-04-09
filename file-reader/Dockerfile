FROM python:3.11-slim

# Установка рабочей директории
WORKDIR /app

# Установка зависимостей
RUN pip install --no-cache-dir fastapi uvicorn

# Копирование файла приложения
COPY main.py .

# Создание папки /data
RUN mkdir -p /data

# Объявление volume для /data
VOLUME ["/data"]

# Открытие порта 8001
EXPOSE 8001

# Запуск приложения
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]