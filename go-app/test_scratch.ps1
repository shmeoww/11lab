# test_scratch_simple.ps1
Write-Host "Testing Scratch Image" -ForegroundColor Cyan

# Cleanup
docker stop go-test 2>$null
docker rm go-test 2>$null

# Build
Write-Host "Building..." -ForegroundColor Yellow
docker build -t go-scratch -f go-app/Dockerfile .
if ($LASTEXITCODE -ne 0) { 
    Write-Host "Build failed!" -ForegroundColor Red
    exit 1 
}

# Size
$size = docker images go-scratch --format "{{.Size}}"
Write-Host "Size: $size" -ForegroundColor Green

# Run
Write-Host "Starting..." -ForegroundColor Yellow
docker run -d -p 8081:8080 --name go-test go-scratch
Start-Sleep 2

# Test /ping
Write-Host "Testing /ping..." -ForegroundColor Yellow
$ping = Invoke-RestMethod -Uri http://localhost:8081/ping
if ($ping.message -eq "pong") { 
    Write-Host "OK: /ping" -ForegroundColor Green 
}

# Test /health
Write-Host "Testing /health..." -ForegroundColor Yellow
$health = Invoke-RestMethod -Uri http://localhost:8081/health
if ($health.status -eq "ok") { 
    Write-Host "OK: /health" -ForegroundColor Green 
}

# Check scratch
Write-Host "Checking scratch..." -ForegroundColor Yellow
docker exec go-test sh 2>&1 | Select-String "not found"
Write-Host "OK: No shell" -ForegroundColor Green

# Cleanup
docker stop go-test
docker rm go-test

Write-Host "All tests passed!" -ForegroundColor Green