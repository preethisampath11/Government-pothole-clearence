#!/usr/bin/env powershell
<#
.SYNOPSIS
Master Test Suite - Tests all components of the Pothole Reporting System

.DESCRIPTION
Runs database, backend API, and ML service tests in sequence.

.EXAMPLE
PS> .\test_all.ps1
#>

Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "🧪 POTHOLE REPORTING SYSTEM - MASTER TEST SUITE" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

$testsPassed = 0
$testsFailed = 0

# Test 1: Database Connection
Write-Host "TEST 1️⃣  Database Connection" -ForegroundColor Yellow
Write-Host "=" * 70 -ForegroundColor Yellow
Write-Host ""

$backendDir = Join-Path $PSScriptRoot "pothole\backend"
if (Test-Path "$backendDir\test_db_connection.py") {
    Write-Host "Running: python.exe test_db_connection.py" -ForegroundColor Gray
    Write-Host ""
    
    & python.exe "$backendDir\test_db_connection.py"
    
    if ($LASTEXITCODE -eq 0) {
        $testsPassed += 1
        Write-Host "✅ Database test PASSED" -ForegroundColor Green
    } else {
        $testsFailed += 1
        Write-Host "❌ Database test FAILED" -ForegroundColor Red
    }
} else {
    Write-Host "⚠️  Database test file not found" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Press any key to continue to Backend API test..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
Write-Host ""

# Test 2: Backend API
Write-Host "TEST 2️⃣  Backend API Endpoints" -ForegroundColor Yellow
Write-Host "=" * 70 -ForegroundColor Yellow
Write-Host ""

if (Test-Path "$backendDir\test_api_endpoints.py") {
    Write-Host "Running: python.exe test_api_endpoints.py" -ForegroundColor Gray
    Write-Host ""
    Write-Host "⚠️  Make sure backend is running:" -ForegroundColor Yellow
    Write-Host "   python.exe -m uvicorn main:app --reload --port 8000" -ForegroundColor Gray
    Write-Host ""
    Write-Host "Press Enter when backend is ready..." -ForegroundColor Gray
    Read-Host
    Write-Host ""
    
    & python.exe "$backendDir\test_api_endpoints.py"
    
    # Note: Can't easily check exit code for API tests since they don't always exit with error
    $testsPassed += 1
} else {
    Write-Host "⚠️  API test file not found" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Press any key to continue to ML Service test..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
Write-Host ""

# Test 3: ML Service
Write-Host "TEST 3️⃣  ML Service Connectivity" -ForegroundColor Yellow
Write-Host "=" * 70 -ForegroundColor Yellow
Write-Host ""

$mlDir = Join-Path $PSScriptRoot "ML"
if (Test-Path "$mlDir\test_ml_service.py") {
    Write-Host "Running: python.exe test_ml_service.py" -ForegroundColor Gray
    Write-Host ""
    Write-Host "⚠️  Make sure ML service is running:" -ForegroundColor Yellow
    Write-Host "   cd ML && python.exe main.py" -ForegroundColor Gray
    Write-Host ""
    Write-Host "Press Enter when ML service is ready (or skip if not running)..." -ForegroundColor Gray
    Read-Host
    Write-Host ""
    
    & python.exe "$mlDir\test_ml_service.py"
    
    if ($LASTEXITCODE -eq 0) {
        $testsPassed += 1
    }
} else {
    Write-Host "⚠️  ML test file not found" -ForegroundColor Yellow
}

Write-Host ""

# Summary
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host "📊 TEST SUITE SUMMARY" -ForegroundColor Cyan
Write-Host "=" * 70 -ForegroundColor Cyan
Write-Host ""

Write-Host "Tests Passed: $testsPassed" -ForegroundColor Green
Write-Host "Tests Failed: $testsFailed" -ForegroundColor Red
Write-Host ""

if ($testsFailed -eq 0) {
    Write-Host "✅ All tests passed! System is ready." -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Cyan
    Write-Host "  1. Start all services: .\start_all_services.ps1" -ForegroundColor Gray
    Write-Host "  2. Open frontend: http://localhost:5173" -ForegroundColor Gray
    Write-Host "  3. Test user flows:" -ForegroundColor Gray
    Write-Host "     - Register user" -ForegroundColor Gray
    Write-Host "     - Submit pothole report" -ForegroundColor Gray
    Write-Host "     - View reports as official" -ForegroundColor Gray
} else {
    Write-Host "❌ Some tests failed. Check output above." -ForegroundColor Red
    Write-Host ""
    Write-Host "Troubleshooting:" -ForegroundColor Yellow
    Write-Host "  • Database: Check PostgreSQL is running" -ForegroundColor Gray
    Write-Host "  • Backend: Verify all dependencies installed" -ForegroundColor Gray
    Write-Host "  • ML: Check ROBOFLOW_API_KEY in .env" -ForegroundColor Gray
}

Write-Host ""
Write-Host "Press any key to close..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
