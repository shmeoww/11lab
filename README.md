# Лабораторная работа №11

**ФИО:** Калинина Дарья Николаевна  
**Группа:** 220032-11  
**Вариант:** 7  

---

## Выполненные задания
- **Задание 1, средняя сложность** — Написать Dockerfile для Python-приложения.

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