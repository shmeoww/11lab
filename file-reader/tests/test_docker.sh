#!/bin/bash
# Тесты для Docker контейнера file-reader
# Запуск: bash test_docker.sh

set -e

# Конфигурация
IMAGE_NAME="file-reader-test"
CONTAINER_NAME="file-reader-test-container"
PORT=8001
BASE_URL="http://localhost:$PORT"
DATA_DIR="./data"

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
GRAY='\033[0;90m'
NC='\033[0m'

# Счетчики тестов
PASSED=0
FAILED=0
TOTAL=0

# Функция для вывода результатов
print_test() {
    local test_name="$1"
    local result="$2"
    local message="$3"
    TOTAL=$((TOTAL + 1))
    
    if [ "$result" -eq 0 ]; then
        echo -e "${GREEN}PASSED${NC} - $test_name"
        PASSED=$((PASSED + 1))
    else
        echo -e "${RED}FAILED${NC} - $test_name"
        if [ -n "$message" ]; then
            echo -e "    ${GRAY}$message${NC}"
        fi
        FAILED=$((FAILED + 1))
    fi
}

# Функция очистки
cleanup() {
    echo -e "\n${YELLOW}Cleaning up...${NC}"
    docker stop $CONTAINER_NAME 2>/dev/null || true
    docker rm $CONTAINER_NAME 2>/dev/null || true
    docker rmi $IMAGE_NAME 2>/dev/null || true
    
    # Удаляем ТОЛЬКО тестовые файлы, но не саму папку data
    if [ -d "$DATA_DIR" ]; then
        echo -e "    ${GRAY}Cleaning test files from $DATA_DIR...${NC}"
        rm -f "$DATA_DIR"/*
    fi
}

# Функция для получения абсолютного пути (решает проблему с пробелами)
get_absolute_path() {
    local path="$1"
    if command -v realpath &> /dev/null; then
        realpath "$path"
    else
        cd "$(dirname "$path")" && pwd
    fi
}

# Очистка перед началом
cleanup

echo "============================================================"
echo -e "${BLUE}TESTING DOCKER CONTAINER: FILE-READER${NC}"
echo "============================================================"

# Создаем или проверяем тестовую директорию
echo -e "\n${YELLOW}Preparing test environment...${NC}"

# Проверяем существование папки data
if [ -d "$DATA_DIR" ]; then
    echo -e "    ${GREEN}Directory $DATA_DIR already exists, using it${NC}"
else
    echo -e "    ${YELLOW}Creating directory $DATA_DIR...${NC}"
    mkdir -p "$DATA_DIR"
    echo -e "    ${GREEN}Directory $DATA_DIR created${NC}"
fi

# Создаем файл БЕЗ BOM
echo -n "Hello Docker!" > "$DATA_DIR/test.txt"
echo -e "    ${GRAY}Created test file: test.txt${NC}"

# ============ ТЕСТ 1: Сборка образа ============
echo -e "\n${YELLOW}TEST 1: Building Docker image${NC}"
docker build --no-cache -t $IMAGE_NAME -f file-reader/Dockerfile file-reader/
print_test "Build image" $?

# ============ ТЕСТ 2: Запуск контейнера ============
echo -e "\n${YELLOW}TEST 2: Running Docker container${NC}"

# Проверяем и освобождаем порт
echo -e "    ${GRAY}Checking if port $PORT is in use...${NC}"
CONTAINERS_USING_PORT=$(docker ps -q --filter "publish=$PORT")
if [ -n "$CONTAINERS_USING_PORT" ]; then
    for cid in $CONTAINERS_USING_PORT; do
        CONTAINER_NAME_PORT=$(docker ps --filter "id=$cid" --format "{{.Names}}")
        echo -e "    ${YELLOW}Stopping container using port $PORT: $CONTAINER_NAME_PORT${NC}"
        docker stop $cid 2>/dev/null || true
    done
fi

# Удаляем старый контейнер
docker rm -f $CONTAINER_NAME 2>/dev/null || true

# Получаем абсолютный путь к data (решает проблему с пробелами в WSL)
DATA_ABSOLUTE_PATH=$(cd "$DATA_DIR" && pwd)
echo -e "    ${GRAY}Data directory: $DATA_ABSOLUTE_PATH${NC}"

# Запускаем контейнер с правильным экранированием пути
docker run -d \
    -p ${PORT}:${PORT} \
    -v "${DATA_ABSOLUTE_PATH}:/data" \
    --name $CONTAINER_NAME \
    $IMAGE_NAME

SUCCESS=$?
print_test "Run container" $SUCCESS

if [ $SUCCESS -ne 0 ]; then
    echo -e "${RED}Container failed to start, skipping remaining tests${NC}"
    cleanup
    exit 1
fi

CONTAINER_ID=$(docker ps --filter "name=$CONTAINER_NAME" --format "{{.ID}}" | head -1)
echo -e "    ${GRAY}Container ID: $CONTAINER_ID${NC}"
echo -e "    ${GRAY}Waiting for application to start...${NC}"
sleep 5

# ============ ТЕСТ 3: Проверка статуса контейнера ============
echo -e "\n${YELLOW}TEST 3: Checking container status${NC}"
STATUS=$(docker ps --filter "name=$CONTAINER_NAME" --format "{{.Status}}" | head -1)
if echo "$STATUS" | grep -q "Up"; then
    print_test "Container running" 0 "Status: $STATUS"
else
    print_test "Container running" 1 "Status: $STATUS"
fi

# ============ ТЕСТ 4: Проверка корневого эндпоинта ============
echo -e "\n${YELLOW}TEST 4: GET /${NC}"
if curl -s -f "$BASE_URL/" | grep -q "File Reader API"; then
    print_test "Root endpoint" 0
else
    print_test "Root endpoint" 1
fi

# ============ ТЕСТ 5: Проверка health ============
echo -e "\n${YELLOW}TEST 5: GET /health${NC}"
HEALTH_RESPONSE=$(curl -s "$BASE_URL/health")
if echo "$HEALTH_RESPONSE" | grep -q '"status":"ok"'; then
    print_test "Health check" 0 "Status: ok"
else
    print_test "Health check" 1 "Response: $HEALTH_RESPONSE"
fi

# ============ ТЕСТ 6: Список файлов ============
echo -e "\n${YELLOW}TEST 6: GET /files${NC}"
FILES_RESPONSE=$(curl -s "$BASE_URL/files")
if echo "$FILES_RESPONSE" | grep -q "test.txt"; then
    print_test "List files" 0
else
    print_test "List files" 1 "Response: $FILES_RESPONSE"
fi

# ============ ТЕСТ 7: Чтение файла ============
echo -e "\n${YELLOW}TEST 7: GET /read/test.txt${NC}"
READ_RESPONSE=$(curl -s "$BASE_URL/read/test.txt")
if echo "$READ_RESPONSE" | grep -q "Hello Docker!"; then
    print_test "Read file" 0
else
    print_test "Read file" 1 "Response: $READ_RESPONSE"
fi

# ============ ТЕСТ 8: Проверка 404 ошибки ============
echo -e "\n${YELLOW}TEST 8: GET /read/notexist.txt (expecting 404)${NC}"
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$BASE_URL/read/notexist.txt")
if [ "$HTTP_CODE" -eq 404 ]; then
    ERROR_RESPONSE=$(curl -s "$BASE_URL/read/notexist.txt")
    if echo "$ERROR_RESPONSE" | grep -q "file_not_found"; then
        print_test "404 error" 0 "Code: 404, Error: file_not_found"
    else
        print_test "404 error" 0 "Code: 404"
    fi
else
    print_test "404 error" 1 "Code: $HTTP_CODE"
fi

# ============ ТЕСТ 9: Создание файла внутри контейнера ============
echo -e "\n${YELLOW}TEST 9: Creating file inside container${NC}"
docker exec $CONTAINER_NAME sh -c "echo 'Container created' > /data/from_container.txt"
print_test "Create file in container" $?

sleep 1
if [ -f "$DATA_DIR/from_container.txt" ]; then
    CONTENT=$(cat "$DATA_DIR/from_container.txt" | tr -d '\n\r')
    if [ "$CONTENT" = "Container created" ]; then
        print_test "File appears on host" 0 "Content: '$CONTENT'"
    else
        print_test "File appears on host" 1 "Content: '$CONTENT'"
    fi
else
    print_test "File appears on host" 1 "File not found"
fi

# ============ ТЕСТ 10: Проверка логов контейнера ============
echo -e "\n${YELLOW}TEST 10: Checking container logs${NC}"
LOGS=$(docker logs $CONTAINER_NAME 2>&1)
if echo "$LOGS" | grep -qE "Uvicorn running|Application startup complete"; then
    print_test "Logs contain Uvicorn startup" 0
else
    print_test "Logs contain Uvicorn startup" 1
fi

# ============ ТЕСТ 11: Остановка контейнера ============
echo -e "\n${YELLOW}TEST 11: Stopping container${NC}"
docker stop $CONTAINER_NAME 2>/dev/null
print_test "Stop container" $?

# ============ ТЕСТ 12: Повторный запуск контейнера ============
echo -e "\n${YELLOW}TEST 12: Restarting container${NC}"
docker start $CONTAINER_NAME 2>/dev/null
sleep 3
HEALTH_RESPONSE=$(curl -s "$BASE_URL/health")
if echo "$HEALTH_RESPONSE" | grep -q '"status":"ok"'; then
    print_test "Restart container" 0 "Health: ok"
else
    print_test "Restart container" 1 "Response: $HEALTH_RESPONSE"
fi

# ============ ТЕСТ 13: Проверка что файлы сохранились ============
echo -e "\n${YELLOW}TEST 13: Files persist after restart${NC}"
FILES_RESPONSE=$(curl -s "$BASE_URL/files")
if echo "$FILES_RESPONSE" | grep -q "test.txt" && echo "$FILES_RESPONSE" | grep -q "from_container.txt"; then
    print_test "Files persist" 0
else
    print_test "Files persist" 1 "Files: $FILES_RESPONSE"
fi

# ============ ИТОГИ ============
echo -e "\n============================================================"
echo -e "${BLUE}TEST RESULTS${NC}"
echo "============================================================"
echo -e "${GREEN}Passed: $PASSED${NC}"
echo -e "${RED}Failed: $FAILED${NC}"
echo -e "${YELLOW}Total:  $TOTAL${NC}"
echo "============================================================"

if [ $TOTAL -gt 0 ]; then
    PERCENT=$((PASSED * 100 / TOTAL))
    if [ $PERCENT -eq 100 ]; then
        echo -e "${GREEN}Success rate: ${PERCENT}%${NC}"
    else
        echo -e "${YELLOW}Success rate: ${PERCENT}%${NC}"
    fi
fi

# Очистка
cleanup

if [ $FAILED -gt 0 ]; then
    echo -e "\n${RED}SOME TESTS FAILED${NC}"
    exit 1
else
    echo -e "\n${GREEN}ALL TESTS PASSED!${NC}"
    exit 0
fi