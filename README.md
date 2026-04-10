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

## **Задание 1, повышенная сложность** — Собрать Go-приложение с поддержкой статической компиляции и запустить в scratc-hобразе.

Для компиляции go.mod
go mod init go-app

Запуск сервера
go run go-app/main.go

Создание докер образа go-scratch
docker build -t go-scratch -f go-app/Dockerfile .
docker run -d -p 8080:8080 --name test-scratch1 go-scratch

Тесты го
go test ./go-app -v
