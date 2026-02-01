#!/usr/bin/env powershell
<#
.SYNOPSIS
Start all three services for the Pothole Reporting System:
- Backend (FastAPI) on port 8000
- ML Service (FastAPI) on port 8001
- Frontend (React + Vite) on port 5173

.DESCRIPTION
This script opens three terminal windows and starts all services.
Requires: Python 3.8+, Node.js 14+, PostgreSQL running

.EXAMPLE
PS> .\start_all_services.ps1
#>

Write-Host "🚀 Starting Pothole Reporting System (All Services)" -ForegroundColor Cyan
Write-Host "=================================================" -ForegroundColor Cyan
Write-Host ""

# Get the root directory
$ROOT = Split-Path -Parent $MyInvocation.MyCommandPath
$BACKEND_DIR = Join-Path $ROOT "pothole\backend"
$ML_DIR = Join-Path $ROOT "ML"
$FRONTEND_DIR = Join-Path $ROOT "pothole\frontend"

# Check directories exist
if (-not (Test-Path $BACKEND_DIR)) {
    Write-Host "❌ Backend directory not found: $BACKEND_DIR" -ForegroundColor Red
    exit 1
}
if (-not (Test-Path $ML_DIR)) {
    Write-Host "❌ ML directory not found: $ML_DIR" -ForegroundColor Red
    exit 1
}
if (-not (Test-Path $FRONTEND_DIR)) {
    Write-Host "❌ Frontend directory not found: $FRONTEND_DIR" -ForegroundColor Red
    exit 1
}

Write-Host "✅ All directories found" -ForegroundColor Green
Write-Host ""

# Start Backend
Write-Host "1️⃣  Starting Backend (FastAPI) on port 8000..." -ForegroundColor Yellow
$backendCommand = @"
cd "$BACKEND_DIR"
Write-Host "✅ Backend directory: $_"
Write-Host ""
Write-Host "Starting uvicorn..." -ForegroundColor Cyan
python.exe -m uvicorn main:app --reload --port 8000
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCommand -WindowTitle "Backend (Port 8000)"

# Wait a bit before starting ML
Start-Sleep -Seconds 2

# Start ML Service
Write-Host "2️⃣  Starting ML Service (FastAPI) on port 8001..." -ForegroundColor Yellow
$mlCommand = @"
cd "$ML_DIR"
Write-Host "✅ ML directory: $_"
Write-Host ""
Write-Host "Starting ML service..." -ForegroundColor Cyan
python.exe main.py
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $mlCommand -WindowTitle "ML Service (Port 8001)"

# Wait a bit before starting Frontend
Start-Sleep -Seconds 2

# Start Frontend
Write-Host "3️⃣  Starting Frontend (React + Vite) on port 5173..." -ForegroundColor Yellow
$frontendCommand = @"
cd "$FRONTEND_DIR"
Write-Host "✅ Frontend directory: $_"
Write-Host ""
Write-Host "Starting Vite dev server..." -ForegroundColor Cyan
npm run dev
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendCommand -WindowTitle "Frontend (Port 5173)"

Write-Host ""
Write-Host "=================================================" -ForegroundColor Cyan
Write-Host "✅ All services starting!" -ForegroundColor Green
Write-Host ""
Write-Host "📍 Service URLs:" -ForegroundColor Cyan
Write-Host "  • Frontend:  http://localhost:5173" -ForegroundColor Cyan
Write-Host "  • Backend:   http://localhost:8000" -ForegroundColor Cyan
Write-Host "  • ML:        http://localhost:8001" -ForegroundColor Cyan
Write-Host ""
Write-Host "📚 Documentation:" -ForegroundColor Cyan
Write-Host "  • Backend API: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "  • ML API:      http://localhost:8001/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "Note: Three new terminal windows have been opened." -ForegroundColor Yellow
Write-Host "Close each to stop the corresponding service." -ForegroundColor Yellow
Write-Host ""
Write-Host "Press any key to close this window..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
