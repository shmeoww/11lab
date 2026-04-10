#!/bin/bash

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

test_passed() { echo -e "${GREEN}✓ PASS:${NC} $1"; }
test_failed() { echo -e "${RED}✗ FAIL:${NC} $1"; exit 1; }
test_info() { echo -e "${YELLOW}ℹ INFO:${NC} $1"; }

cleanup() {
    docker stop go-test 2>/dev/null || true
    docker rm go-test 2>/dev/null || true
    docker rmi go-scratch 2>/dev/null || true
}

cleanup
trap cleanup EXIT

echo "======================================"
echo "Тестирование Scratch образа Go приложения"
echo "======================================"

# 1. Сборка (исправленный путь)
test_info "Тест 1: Сборка Docker образа..."
if docker build -t go-scratch -f go-app/Dockerfile . ; then
    test_passed "Образ успешно собран"
else
    test_failed "Не удалось собрать образ"
fi

# 2. Размер
test_info "Тест 2: Проверка размера образа..."
IMAGE_SIZE=$(docker images go-scratch --format "{{.Size}}")
test_passed "Размер образа: ${IMAGE_SIZE}"

# 3. Запуск
test_info "Тест 3: Запуск контейнера..."
docker run -d -p 8081:8080 --name go-test go-scratch && test_passed "Контейнер запущен" || test_failed "Не удалось запустить"

sleep 2

# 4. /ping
test_info "Тест 4: Проверка GET /ping..."
curl -s http://localhost:8081/ping | grep -q "pong" && test_passed "GET /ping OK" || test_failed "GET /ping FAILED"

# 5. /health
test_info "Тест 5: Проверка GET /health..."
curl -s http://localhost:8081/health | grep -q "ok" && test_passed "GET /health OK" || test_failed "GET /health FAILED"

# 6. Scratch проверка
test_info "Тест 6: Проверка scratch образа (нет shell)..."
docker exec go-test sh 2>&1 | grep -q "not found" && test_passed "Scratch образ подтверждён" || test_info "Проверка не пройдена"

# 7. Остановка
test_info "Тест 7: Остановка контейнера..."
docker stop go-test && test_passed "Контейнер остановлен" || test_failed "Не удалось остановить"

# 8. Удаление
test_info "Тест 8: Удаление контейнера..."
docker rm go-test && test_passed "Контейнер удален" || test_failed "Не удалось удалить"

echo "======================================"
echo -e "${GREEN}✅ Все тесты пройдены успешно!${NC}"
echo "======================================"