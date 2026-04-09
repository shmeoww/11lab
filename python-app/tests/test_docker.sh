#!/bin/bash

# python-app/tests/test_docker.sh

set -e  # Останавливаем скрипт при любой ошибке

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}=== Тестирование Docker образа FastAPI приложения ===${NC}"

# Функция очистки в конце
cleanup() {
    echo -e "\n${YELLOW}Очистка...${NC}"
    echo "Останавливаем и удаляем контейнер..."
    docker stop test-container 2>/dev/null || true
    docker rm test-container 2>/dev/null || true
    echo -e "${GREEN}Очистка завершена${NC}"
}

# Устанавливаем trap для очистки при выходе (даже при ошибке)
trap cleanup EXIT

# 1. Собираем образ
echo -e "\n${YELLOW}[1/7] Сборка Docker образа...${NC}"
docker build -t fastapi-test ./python-app
echo -e "${GREEN}Образ успешно собран${NC}"

# 2. Запускаем контейнер
echo -e "\n${YELLOW}[2/7] Запуск контейнера...${NC}"
docker run -d -p 8001:8000 --name test-container fastapi-test
echo -e "${GREEN}Контейнер запущен на порту 8001${NC}"

# 3. Ждём 3 секунды
echo -e "\n${YELLOW}[3/7] Ожидание запуска сервера (3 секунды)...${NC}"
sleep 3

# 4. Проверяем GET /
echo -e "\n${YELLOW}[4/7] Проверка GET / ...${NC}"
RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8001/)
if [ "$RESPONSE" = "200" ]; then
    echo -e "${GREEN}✓ GET / вернул статус 200${NC}"
    curl -s http://localhost:8001/ | python3 -m json.tool 2>/dev/null || curl -s http://localhost:8001/
else
    echo -e "${RED}✗ GET / вернул статус $RESPONSE (ожидался 200)${NC}"
    exit 1
fi

# 5. Проверяем GET /health
echo -e "\n${YELLOW}[5/7] Проверка GET /health ...${NC}"
RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8001/health)
if [ "$RESPONSE" = "200" ]; then
    echo -e "${GREEN}✓ GET /health вернул статус 200${NC}"
    curl -s http://localhost:8001/health | python3 -m json.tool 2>/dev/null || curl -s http://localhost:8001/health
else
    echo -e "${RED}✗ GET /health вернул статус $RESPONSE (ожидался 200)${NC}"
    exit 1
fi

# 6. Дополнительная проверка содержимого
echo -e "\n${YELLOW}[6/7] Проверка содержимого ответов...${NC}"
ROOT_BODY=$(curl -s http://localhost:8001/)
HEALTH_BODY=$(curl -s http://localhost:8001/health)

if echo "$ROOT_BODY" | grep -q "Hello World"; then
    echo -e "${GREEN}✓ GET / содержит 'Hello World'${NC}"
else
    echo -e "${RED}✗ GET / не содержит 'Hello World'${NC}"
    exit 1
fi

if echo "$HEALTH_BODY" | grep -q "ok"; then
    echo -e "${GREEN}✓ GET /health содержит 'ok'${NC}"
else
    echo -e "${RED}✗ GET /health не содержит 'ok'${NC}"
    exit 1
fi

# 7. Выводим логи (опционально)
echo -e "\n${YELLOW}[7/7] Логи контейнера (последние 10 строк):${NC}"
docker logs --tail 10 test-container

# Успешное завершение
echo -e "\n${GREEN}✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!${NC}"
exit 0