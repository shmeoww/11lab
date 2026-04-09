# python-app/tests/test_docker.ps1

Write-Host "=== Testing Docker Image for FastAPI App ===" -ForegroundColor Yellow

# Cleanup function
function Cleanup {
    Write-Host "`nCleaning up..." -ForegroundColor Yellow
    docker stop test-container 2>$null
    docker rm test-container 2>$null
    Write-Host "Cleanup completed" -ForegroundColor Green
}

# 1. Build image
Write-Host "`n[1/7] Building Docker image..." -ForegroundColor Yellow
docker build -t fastapi-test ./python-app
if ($LASTEXITCODE -ne 0) { 
    Write-Host "Failed to build image" -ForegroundColor Red
    exit 1 
}
Write-Host "Image built successfully" -ForegroundColor Green

# 2. Run container
Write-Host "`n[2/7] Starting container..." -ForegroundColor Yellow
docker run -d -p 8001:8000 --name test-container fastapi-test
Write-Host "Container started on port 8001" -ForegroundColor Green

# 3. Wait 3 seconds
Write-Host "`n[3/7] Waiting for server to start (3 seconds)..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# 4. Check GET /
Write-Host "`n[4/7] Checking GET / ..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8001/" -UseBasicParsing
    if ($response.StatusCode -eq 200) {
        Write-Host "✓ GET / returned status 200" -ForegroundColor Green
        $response.Content
    } else {
        Write-Host "✗ GET / returned status $($response.StatusCode)" -ForegroundColor Red
        Cleanup
        exit 1
    }
} catch {
    Write-Host "✗ GET / failed" -ForegroundColor Red
    Cleanup
    exit 1
}

# 5. Check GET /health
Write-Host "`n[5/7] Checking GET /health ..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8001/health" -UseBasicParsing
    if ($response.StatusCode -eq 200) {
        Write-Host "✓ GET /health returned status 200" -ForegroundColor Green
        $response.Content
    } else {
        Write-Host "✗ GET /health returned status $($response.StatusCode)" -ForegroundColor Red
        Cleanup
        exit 1
    }
} catch {
    Write-Host "✗ GET /health failed" -ForegroundColor Red
    Cleanup
    exit 1
}

# 6. Check content
Write-Host "`n[6/7] Checking response content..." -ForegroundColor Yellow
$rootBody = (Invoke-WebRequest -Uri "http://localhost:8001/" -UseBasicParsing).Content
$healthBody = (Invoke-WebRequest -Uri "http://localhost:8001/health" -UseBasicParsing).Content

if ($rootBody -match "Hello World") {
    Write-Host "✓ GET / contains 'Hello World'" -ForegroundColor Green
} else {
    Write-Host "✗ GET / does not contain 'Hello World'" -ForegroundColor Red
    Cleanup
    exit 1
}

if ($healthBody -match "ok") {
    Write-Host "✓ GET /health contains 'ok'" -ForegroundColor Green
} else {
    Write-Host "✗ GET /health does not contain 'ok'" -ForegroundColor Red
    Cleanup
    exit 1
}

# 7. Show logs
Write-Host "`n[7/7] Container logs (last 10 lines):" -ForegroundColor Yellow
docker logs --tail 10 test-container

Write-Host "`n✅ ALL TESTS PASSED SUCCESSFULLY!" -ForegroundColor Green
Cleanup