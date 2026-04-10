# Stage 1: Сборка Rust модуля
FROM rust:1.85-slim AS rust-builder

WORKDIR /build

# Установка зависимостей и Python для maturin
RUN apt-get update && apt-get install -y \
    pkg-config \
    libssl-dev \
    python3 \
    python3-pip \
    python3-venv \
    && rm -rf /var/lib/apt/lists/*

# Устанавливаем maturin через pip (надёжный способ)
RUN pip3 install maturin --break-system-packages

# Копируем файлы для сборки Rust
COPY Cargo.toml Cargo.lock* ./
COPY src ./src

# Собираем wheel
RUN maturin build --release --out dist

# Stage 2: Финальный образ с Python
FROM python:3.11-slim

WORKDIR /app

# Копируем wheel из первого этапа
COPY --from=rust-builder /build/dist/*.whl /tmp/

# Устанавливаем wheel и зависимости Python
RUN pip install --no-cache-dir /tmp/*.whl && \
    pip install --no-cache-dir fastapi uvicorn && \
    rm -rf /tmp/*.whl

# Копируем Python приложение
COPY python ./python

# Открываем порт
EXPOSE 8000

# Запускаем приложение
CMD ["uvicorn", "python.main:app", "--host", "0.0.0.0", "--port", "8000"]