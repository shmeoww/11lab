# Тесты для Docker контейнера file-reader
# Запуск: .\test_docker.ps1

param(
    [switch]$KeepContainers
)

# Конфигурация
$IMAGE_NAME = "file-reader-test"
$CONTAINER_NAME = "file-reader-test-container"
$PORT = 8001
$BASE_URL = "http://localhost:$PORT"
$DATA_DIR = ".\data"

# Счетчики
$PASSED = 0
$FAILED = 0
$TOTAL = 0

# Функция для вывода результатов
function Test-Result {
    param(
        [string]$TestName,
        [bool]$Success,
        [string]$Message = ""
    )
    
    $script:TOTAL++
    
    if ($Success) {
        Write-Host "PASSED - $TestName" -ForegroundColor Green
        $script:PASSED++
    } else {
        Write-Host "FAILED - $TestName" -ForegroundColor Red
        if ($Message) {
            Write-Host "    $Message" -ForegroundColor Gray
        }
        $script:FAILED++
    }
}

# Функция очистки
function Cleanup {
    Write-Host ""
    Write-Host "Cleaning up..." -ForegroundColor Yellow
    
    if (-not $KeepContainers) {
        docker stop $CONTAINER_NAME 2>$null
        docker rm $CONTAINER_NAME 2>$null
        docker rmi $IMAGE_NAME 2>$null
    }
    
    # Удаляем ТОЛЬКО тестовые файлы, но не саму папку data
    if (Test-Path $DATA_DIR) {
        Write-Host "    Cleaning test files from $DATA_DIR..." -ForegroundColor Gray
        Remove-Item -Path "$DATA_DIR\*" -Recurse -Force -ErrorAction SilentlyContinue
    }
}

# Функция для освобождения порта
function Free-Port {
    param([int]$Port)
    
    Write-Host "    Checking if port $Port is in use..." -ForegroundColor Gray
    $containersUsingPort = docker ps -q --filter "publish=$Port"
    
    if ($containersUsingPort) {
        foreach ($cid in $containersUsingPort) {
            $containerName = docker ps --filter "id=$cid" --format "{{.Names}}"
            Write-Host "    Stopping container using port ${Port}: $containerName" -ForegroundColor Yellow
            docker stop $cid 2>$null | Out-Null
        }
        Write-Host "    Port $Port is now free" -ForegroundColor Gray
    } else {
        Write-Host "    Port $Port is free" -ForegroundColor Gray
    }
}

# Очистка перед началом
Cleanup

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "TESTING DOCKER CONTAINER: FILE-READER" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

# Создаем или проверяем тестовую директорию
Write-Host ""
Write-Host "Preparing test environment..." -ForegroundColor Yellow

# Проверяем существование папки data
if (Test-Path $DATA_DIR) {
    Write-Host "    Directory $DATA_DIR already exists, using it" -ForegroundColor Green
} else {
    Write-Host "    Creating directory $DATA_DIR..." -ForegroundColor Yellow
    New-Item -ItemType Directory -Path $DATA_DIR -Force | Out-Null
    Write-Host "    Directory $DATA_DIR created" -ForegroundColor Green
}

# Создаем файл БЕЗ BOM (исправление проблемы с Ã¯Â»Â¿)
$Utf8NoBom = New-Object System.Text.UTF8Encoding $false
[System.IO.File]::WriteAllText("$DATA_DIR\test.txt", "Hello Docker!", $Utf8NoBom)
Write-Host "    Created test file: test.txt (UTF-8 without BOM)" -ForegroundColor Gray

# ============ ТЕСТ 1: Сборка образа ============
Write-Host ""
Write-Host "TEST 1: Building Docker image" -ForegroundColor Yellow
$result = docker build --no-cache -t $IMAGE_NAME -f file-reader/Dockerfile file-reader/ 2>&1
$success = $LASTEXITCODE -eq 0
Test-Result "Build image" $success

if (-not $success) {
    Write-Host "    Build output:" -ForegroundColor Red
    Write-Host $result -ForegroundColor Red
    Write-Host "Build failed, cannot continue" -ForegroundColor Red
    Cleanup
    exit 1
}

# ============ ТЕСТ 2: Запуск контейнера ============
Write-Host ""
Write-Host "TEST 2: Running Docker container" -ForegroundColor Yellow

# Освобождаем порт перед запуском
Free-Port -Port $PORT

$dataPath = (Resolve-Path $DATA_DIR).Path

# Удаляем старый контейнер если есть
docker rm -f $CONTAINER_NAME 2>$null | Out-Null

# Запускаем контейнер
$runResult = docker run -d -p ${PORT}:${PORT} -v "${dataPath}:/data" --name $CONTAINER_NAME $IMAGE_NAME 2>&1
$success = $LASTEXITCODE -eq 0

if (-not $success) {
    Write-Host "    Error: $runResult" -ForegroundColor Red
}
Test-Result "Run container" $success

if (-not $success) {
    Write-Host "Container failed to start, skipping remaining tests" -ForegroundColor Red
    Cleanup
    exit 1
}

$containerId = docker ps --filter "name=$CONTAINER_NAME" --format "{{.ID}}" | Select-Object -First 1
Write-Host "    Container ID: $containerId" -ForegroundColor Gray
Write-Host "    Waiting for application to start..." -ForegroundColor Gray
Start-Sleep -Seconds 5

# ============ ТЕСТ 3: Проверка статуса контейнера ============
Write-Host ""
Write-Host "TEST 3: Checking container status" -ForegroundColor Yellow
$status = (docker ps --filter "name=$CONTAINER_NAME" --format "{{.Status}}" | Select-Object -First 1)
if ($status) {
    $success = $status -like "*Up*"
} else {
    $success = $false
    $status = "Container not found"
}
Test-Result "Container running" $success -Message "Status: $status"

# ============ ТЕСТ 4: Проверка корневого эндпоинта ============
Write-Host ""
Write-Host "TEST 4: GET /" -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$BASE_URL/" -Method Get -TimeoutSec 5 -ErrorAction Stop
    $success = $response.app -eq "File Reader API"
    Test-Result "Root endpoint" $success -Message "App: $($response.app)"
} catch {
    Test-Result "Root endpoint" $false -Message $_.Exception.Message
}

# ============ ТЕСТ 5: Проверка health ============
Write-Host ""
Write-Host "TEST 5: GET /health" -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$BASE_URL/health" -Method Get -TimeoutSec 5 -ErrorAction Stop
    $success = $response.status -eq "ok"
    Test-Result "Health check" $success -Message "Status: $($response.status)"
} catch {
    Test-Result "Health check" $false -Message $_.Exception.Message
}

# ============ ТЕСТ 6: Список файлов ============
Write-Host ""
Write-Host "TEST 6: GET /files" -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$BASE_URL/files" -Method Get -TimeoutSec 5 -ErrorAction Stop
    $files = $response.files
    $success = $files -contains "test.txt"
    Test-Result "List files" $success -Message "Found files: $($files -join ', ')"
} catch {
    Test-Result "List files" $false -Message $_.Exception.Message
}

# ============ ТЕСТ 7: Чтение файла ============
Write-Host ""
Write-Host "TEST 7: GET /read/test.txt" -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$BASE_URL/read/test.txt" -Method Get -TimeoutSec 5 -ErrorAction Stop
    $content = $response.content
    
    # Убираем возможный BOM и нормализуем переносы строк для сравнения
    $cleanContent = $content -replace '^\uFEFF', '' -replace "`r`n", "`n" -replace "`r", "`n"
    $expected = "Hello Docker!"
    
    $success = $cleanContent.Trim() -eq $expected
    
    if (-not $success) {
        Write-Host "    Expected: '$expected'" -ForegroundColor Gray
        Write-Host "    Actual:   '$cleanContent'" -ForegroundColor Gray
    }
    
    Test-Result "Read file" $success -Message "Size: $($response.size) bytes"
} catch {
    Test-Result "Read file" $false -Message $_.Exception.Message
}

# ============ ТЕСТ 8: Проверка 404 ошибки ============
Write-Host ""
Write-Host "TEST 8: GET /read/notexist.txt (expecting 404)" -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "$BASE_URL/read/notexist.txt" -Method Get -TimeoutSec 5 -ErrorAction SilentlyContinue
    $success = $false
} catch {
    if ($_.Exception.Response) {
        $statusCode = $_.Exception.Response.StatusCode.value__
        $success = $statusCode -eq 404
        
        # Проверяем тело ответа
        if ($success) {
            try {
                $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
                $responseBody = $reader.ReadToEnd() | ConvertFrom-Json
                $errorType = $responseBody.detail.error
                Test-Result "404 error" $success -Message "Code: $statusCode, Error: $errorType"
            } catch {
                Test-Result "404 error" $success -Message "Code: $statusCode"
            }
        } else {
            Test-Result "404 error" $false -Message "Code: $statusCode"
        }
    } else {
        Test-Result "404 error" $false -Message $_.Exception.Message
    }
}

# ============ ТЕСТ 9: Создание файла внутри контейнера ============
Write-Host ""
Write-Host "TEST 9: Creating file inside container" -ForegroundColor Yellow
$execResult = docker exec $CONTAINER_NAME sh -c "echo 'Container created' > /data/from_container.txt" 2>&1
$success = $LASTEXITCODE -eq 0
Test-Result "Create file in container" $success

if ($success) {
    Start-Sleep -Seconds 1
    $hostFile = "$DATA_DIR\from_container.txt"
    if (Test-Path $hostFile) {
        $content = Get-Content $hostFile -Raw
        $success2 = $content.Trim() -eq "Container created"
        Test-Result "File appears on host" $success2 -Message "Content: '$($content.Trim())'"
    } else {
        Test-Result "File appears on host" $false -Message "File not found on host"
    }
} else {
    Write-Host "    Error: $execResult" -ForegroundColor Red
}

# ============ ТЕСТ 10: Проверка логов контейнера ============
Write-Host ""
Write-Host "TEST 10: Checking container logs" -ForegroundColor Yellow
$logs = docker logs $CONTAINER_NAME 2>&1 | Out-String
$success = ($logs -match "Uvicorn running") -or ($logs -match "Application startup complete")
Test-Result "Logs contain Uvicorn startup" $success

# ============ ТЕСТ 11: Остановка контейнера ============
Write-Host ""
Write-Host "TEST 11: Stopping container" -ForegroundColor Yellow
docker stop $CONTAINER_NAME 2>&1 | Out-Null
$success = $LASTEXITCODE -eq 0
Test-Result "Stop container" $success

# ============ ТЕСТ 12: Повторный запуск контейнера ============
Write-Host ""
Write-Host "TEST 12: Restarting container" -ForegroundColor Yellow
docker start $CONTAINER_NAME 2>&1 | Out-Null
Start-Sleep -Seconds 3
try {
    $response = Invoke-RestMethod -Uri "$BASE_URL/health" -Method Get -TimeoutSec 5 -ErrorAction Stop
    $success = $response.status -eq "ok"
    Test-Result "Restart container" $success -Message "Health status: $($response.status)"
} catch {
    Test-Result "Restart container" $false -Message $_.Exception.Message
}

# ============ ТЕСТ 13: Проверка что файлы сохранились после перезапуска ============
Write-Host ""
Write-Host "TEST 13: Files persist after restart" -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "$BASE_URL/files" -Method Get -TimeoutSec 5 -ErrorAction Stop
    $files = $response.files
    $success = ($files -contains "test.txt") -and ($files -contains "from_container.txt")
    Test-Result "Files persist" $success -Message "Files: $($files -join ', ')"
} catch {
    Test-Result "Files persist" $false -Message $_.Exception.Message
}

# ============ ИТОГИ ============
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "TEST RESULTS" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Passed: $PASSED" -ForegroundColor Green
Write-Host "Failed: $FAILED" -ForegroundColor Red
Write-Host "Total:  $TOTAL" -ForegroundColor Yellow
Write-Host "============================================================" -ForegroundColor Cyan

# Процент прохождения
if ($TOTAL -gt 0) {
    $percent = [math]::Round(($PASSED / $TOTAL) * 100, 2)
    $color = if ($percent -eq 100) { "Green" } else { "Yellow" }
    Write-Host "Success rate: $percent%" -ForegroundColor $color
}

# Очистка
Cleanup

if ($FAILED -gt 0) {
    Write-Host ""
    Write-Host "SOME TESTS FAILED" -ForegroundColor Red
    exit 1
} else {
    Write-Host ""
    Write-Host "ALL TESTS PASSED!" -ForegroundColor Green
    exit 0
}