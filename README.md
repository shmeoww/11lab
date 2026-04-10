# Лабораторная работа №11

**ФИО:** Калинина Дарья Николаевна  
**Группа:** 220032-11  
**Вариант:** 7  

---

## Выполненные задания
- **Задание 1, средняя сложность** — Написать Dockerfile для Python-приложения.
- **Задание 7, средняя сложность** — Использовать volume для обмена данными между контейнерами.
- **Задание 9, средняя сложность** — Ограничить ресурсы (CPU, память) для контейнеров.
- **Задание 1, повышенная сложность** — Собрать Go-приложение с поддержкой статической компиляции и запустить в scratch-образе.
- **Задание 7, повышенная сложность** — Создать multi-stage сборку для Python-приложения с Rust-расширением.
---

## **Задание 1, средняя сложность** — Написать Dockerfile для Python-приложения.
### Запуск
### Предварительные требования

1. Установлен Docker Desktop (с официального сайта)
2. Установлен WSL2 с дистрибутивом Ubuntu
3. Включена интеграция WSL в Docker Desktop:
   - Откройте Docker Desktop → Settings → Resources → WSL Integration
   - Включите "Enable integration with my default WSL distro"
   - Выберите ваш дистрибутив (например, Ubuntu)

```bash
# 1. Проверка Docker
docker --version

# 2. Сборка
docker build --no-cache -t test-app ./python-app

# 3. Запуск
docker run -d -p 8000:8000 --name my-app test-app

# 4. Тесты Python
pytest python-app/tests/ -v

# 5. Тесты Docker (Windows без WSL)
powershell -ExecutionPolicy Bypass -File python-app/tests/test_docker.ps1

# 6. Тесты Docker (WSL)
wsl -d Ubuntu
bash python-app/tests/test_docker.sh
```

## **Задание 7, средняя сложность** — Использовать volume для обмена данными между контейнерами.
#Контейнеры из python-app и file-reader
### Запуск отдельного контейнера (file-reader)

```bash
# 1. Проверка Docker
docker --version

# 2. Сборка образа
docker build --no-cache -t test-reader ./file-reader

# 3. Запуск с монтированием volume
docker run -d -p 8001:8001 -v ${PWD}/data:/data --name my-reader test-reader

# 4. Тесты Python
pytest file-reader/tests/test_api.py -v

# 5. Тесты Docker (Windows без WSL)
powershell -ExecutionPolicy Bypass -File file-reader/tests/test_docker.ps1

# 6. Тесты Docker (WSL)
wsl -d Ubuntu
bash file-reader/tests/test_docker.sh
```

### Запуск обоих контейнеров через Docker Compose

```bash
# 1. Запуск обоих контейнеров с общим volume
docker-compose up -d

# 2. Проверка статуса
docker-compose ps

# file-reader создает файл через команду в контейнере
docker exec file-reader sh -c "echo 'От читателя' > /data/from_reader.txt"
# python-app создает файл внутри себя
docker exec python-app sh -c "echo 'От приложения' > /data/from_app.txt"

# 3. Запуск тестов
pytest tests/test_shared_mode.py -v -s
```
## **Задание 9, средняя сложность** — Ограничить ресурсы (CPU, память) для контейнеров.

### **Описание**
В этом задании для контейнеров `python-app` и `file-reader` настроены ограничения ресурсов:
- **CPU**: не более 0.5 ядра
- **Память**: не более 256 MB
- **Healthcheck**: автоматическая проверка работоспособности

Ограничения заданы в `docker-compose.yml` через секцию `deploy.resources.limits`.

### Запуск
```bash
#Для применения лимитов нужен флаг --compatibility:
docker-compose --compatibility up -d

#1.Проверка ограничений CPU и памяти
pytest tests/test_resource_limits.py -v -s

#2.Проверка поведения при нагрузке на память
pytest tests/test_memory_limit.py -v -s
```

## **Задание 1, повышенная сложность** — Собрать Go-приложение с поддержкой статической компиляции и запустить в scratch-образе

### Подготовка модуля Go

```bash
# Инициализация модуля
go mod init go-app
```

### Локальный запуск сервера

```bash
# Запуск сервера без контейнера
go run go-app/main.go
```

Сервер будет доступен по адресу: `http://localhost:8080`

- `GET /ping` — возвращает `{"message": "pong"}`
- `GET /health` — возвращает `{"status": "ok"}`

---

### Работа с Docker

#### Сборка образа

```bash
docker build -t go-scratch -f go-app/Dockerfile .
```

#### Запуск контейнера

```bash
docker run -d -p 8080:8080 --name test-scratch1 go-scratch
```

| Параметр | Значение |
|----------|----------|
| `-d` | Запуск в фоне (detached mode) |
| `-p 8080:8080` | Проброс порта `host:container` |
| `--name test-scratch1` | Имя контейнера |
| `go-scratch` | Имя образа |

---

### Тестирование

#### Unit-тесты Go

```bash
# Запуск всех unit-тестов с подробным выводом
go test ./go-app -v
```

#### Интеграционные тесты Docker-образа

| Платформа | Команда |
|-----------|---------|
| **WSL / Linux** | `wsl -d Ubuntu`<br>`bash go-app/tests/test_scratch.sh` |
| **PowerShell** | `powershell -ExecutionPolicy Bypass -File go-app/tests/test_scratch.ps1` |

---

### Что проверяют интеграционные тесты

| № | Проверка | Ожидаемый результат |
|---|----------|---------------------|
| 1 | Сборка Docker-образа | Успешная сборка |
| 2 | Размер образа | Отображение размера |
| 3 | Запуск контейнера | Контейнер стартует |
| 4 | `GET /ping` | `{"message": "pong"}` |
| 5 | `GET /health` | `{"status": "ok"}` |
| 6 | Отсутствие shell | `sh: not found` (scratch) |
| 7 | Остановка контейнера | Успешная остановка |
| 8 | Удаление контейнера | Успешное удаление |
---

## **Задание 7, повышенная сложность** — Создать multi-stage сборку для Python-приложения с Rust-расширением

### Подготовка Rust модуля

#### Создание структуры проекта

```bash
# Создаём файлы Rust модуля
# py-rust-app/src/lib.rs
# py-rust-app/Cargo.toml
```

#### Проверка Rust модуля

```bash
# Запуск тестов Rust
cargo test --manifest-path ./py-rust-app/Cargo.toml
```

Ожидаемый результат: все тесты проходят ✅

---

### Интеграция с Python через maturin

#### Установка maturin

```bash
# Установка в виртуальное окружение
pip install maturin
```

#### Создание pyproject.toml

Файл: `py-rust-app/pyproject.toml`

```toml
[build-system]
requires = ["maturin>=1.0,<2.0"]
build-backend = "maturin"

[project]
name = "py-rust-app"
version = "0.1.0"
requires-python = ">=3.8"

[tool.maturin]
module-name = "py_rust_app"
manifest-path = "Cargo.toml"
```

#### Сборка и установка модуля

```bash
# Переход в папку проекта
cd py-rust-app

# Сборка wheel пакета
maturin build --release

# Ручная установка (если в пути есть русские буквы)
pip install --force-reinstall .\target\wheels\py_rust_app-0.1.0-cp311-cp311-win_amd64.whl
```

#### Альтернативный способ: через виртуальное окружение

```bash
# Создание окружения
python -m venv venv

# Активация (PowerShell)
.\venv\Scripts\Activate.ps1

# Установка maturin и сборка
pip install maturin
maturin develop
```

#### Проверка установки модуля

```bash
python -c "import py_rust_app; print('Модуль загружен!'); print(f'sum_squares([1,2,3]) = {py_rust_app.sum_squares([1,2,3])}')"
```

Ожидаемый вывод:
```
Модуль загружен!
sum_squares([1,2,3]) = 14
```

---

### Создание FastAPI сервера

#### Установка зависимостей

```bash
pip install fastapi uvicorn
```

#### Запуск сервера для разработки

```bash
cd py-rust-app/python
uvicorn main:app --reload
```

Сервер доступен по адресу: `http://127.0.0.1:8000`

| Эндпоинт | Метод | Описание |
|----------|-------|----------|
| `/health` | GET | Проверка состояния `{"status": "ok"}` |
| `/calculate` | POST | Вычисление суммы квадратов `{"numbers": [1,2,3]}` |

---

### Docker контейнеризация

#### Важно: обновление Cargo.toml

```toml
[dependencies]
pyo3 = { version = "0.23", features = ["extension-module"] }
```

#### Сборка и запуск образа

```bash
# Переход в папку с Dockerfile
cd py-rust-app

# Сборка образа
docker build -t rust-math-api .

# Запуск контейнера
docker run -p 8000:8000 rust-math-api
```

---

### Тестирование

#### 1. Rust unit тесты

```bash
cargo test --manifest-path ./py-rust-app/Cargo.toml
```

#### 2. Python тесты Rust модуля

```bash
cd py-rust-app
pytest tests/test_rust.py -v
```

#### 3. API тесты (требуется запущенный сервер)

**Терминал 1 — запуск сервера в контейнере:**
```bash
docker run -p 8000:8000 rust-math-api
```

**Терминал 2 — запуск тестов:**
```bash
# Установка requests (если не установлен)
pip install requests

# Переход в папку и запуск тестов
cd py-rust-app
pytest tests/test_api.py -v
```

#### 4. Запуск всех тестов сразу

```bash
pytest tests/ -v
```

---

### Сводка команд

| Действие | Команда |
|----------|---------|
| Тесты Rust | `cargo test --manifest-path ./py-rust-app/Cargo.toml` |
| Тесты модуля | `pytest py-rust-app/tests/test_rust.py -v` |
| Тесты API | `pytest py-rust-app/tests/test_api.py -v` |
| Все тесты | `pytest py-rust-app/tests/ -v` |
| Сборка Docker | `docker build -t rust-math-api ./py-rust-app` |
| Запуск Docker | `docker run -p 8000:8000 rust-math-api` |
| Сборка wheel | `cd py-rust-app && maturin build --release` |
---