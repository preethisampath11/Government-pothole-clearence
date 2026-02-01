# Quick Reference - Test Commands

## One-Line Quick Tests

### Test Database Connection
```powershell
cd "p:\Pothole detection\pothole\backend" && python.exe test_db_connection.py
```

### Test Backend API (requires backend running)
```powershell
cd "p:\Pothole detection\pothole\backend" && python.exe test_api_endpoints.py
```

### Test ML Service (requires ML running)
```powershell
cd "p:\Pothole detection\ML" && python.exe test_ml_service.py
```

### Run All Tests
```powershell
cd "p:\Pothole detection" && .\test_all.ps1
```

## Start All Services

```powershell
cd "p:\Pothole detection" && .\start_all_services.ps1
```

Then open http://localhost:5173

## Manual Service Startup (Separate Terminals)

**Terminal 1 - Backend**:
```powershell
cd "p:\Pothole detection\pothole\backend"
python.exe -m uvicorn main:app --reload --port 8000
```

**Terminal 2 - ML Service**:
```powershell
cd "p:\Pothole detection\ML"
python.exe main.py
```

**Terminal 3 - Frontend**:
```powershell
cd "p:\Pothole detection\pothole\frontend"
npm run dev
```

## Quick Health Checks

```powershell
# Backend health
curl http://localhost:8000/health

# ML health
curl http://localhost:8001/health

# Frontend
Open http://localhost:5173
```

## Quick Test Endpoints

```powershell
# Register user
curl -X POST http://localhost:8000/register `
  -d "username=test&password=pass123&role=citizen"

# Login
curl -X POST http://localhost:8000/login `
  -d "username=test&password=pass123"

# Submit report (no image)
curl -X POST http://localhost:8000/report `
  -d "latitude=40.7128&longitude=-74.0060"

# Submit report (with image)
curl -X POST http://localhost:8000/report `
  -F "latitude=40.7128" `
  -F "longitude=-74.0060" `
  -F "image=@ML/sample_images/pothole1.jfif"
```

## Database Quick Commands

```powershell
# Test database connection
psql -U postgres -d potholes -c "SELECT 1;"

# View all reports
psql -U postgres -d potholes -c "SELECT * FROM pothole_reports;"

# View users
psql -U postgres -d potholes -c "SELECT * FROM users;"

# Count records
psql -U postgres -d potholes -c "SELECT COUNT(*) FROM pothole_reports;"

# Create database
cd "p:\Pothole detection\pothole\backend" && python.exe create_db.py

# Migrate schema
cd "p:\Pothole detection\pothole\backend" && python.exe migrate_db.py
```

## Troubleshooting Quick Fixes

```powershell
# Port already in use
Get-NetTCPConnection -LocalPort 8000 | Stop-Process -Force
Get-NetTCPConnection -LocalPort 8001 | Stop-Process -Force
Get-NetTCPConnection -LocalPort 5173 | Stop-Process -Force

# Kill all Python processes
Get-Process python | Stop-Process -Force

# Clear browser storage (from F12 console)
# localStorage.clear()
# sessionStorage.clear()

# Reinstall Python dependencies
pip install -r requirements.txt --upgrade

# Reinstall Node dependencies
npm install
npm ci

# Restart PostgreSQL
net stop postgresql-x64-14
net start postgresql-x64-14
```

## API Documentation

- **Backend Swagger**: http://localhost:8000/docs
- **ML Swagger**: http://localhost:8001/docs
- **Frontend**: http://localhost:5173

## Test Files Location

```
p:\Pothole detection\
├── test_all.ps1                    ← Run this first
├── TEST_SUITE_SUMMARY.md           ← You are here
├── TESTING_GUIDE.md                ← Detailed guide
├── README.md                       ← Getting started
├── INTEGRATION_GUIDE.md            ← Architecture
├── pothole/backend/
│   ├── test_db_connection.py       ← Database test
│   └── test_api_endpoints.py       ← API test
└── ML/
    └── test_ml_service.py          ← ML test
```

## Common Issues

| Problem | Command to Fix |
|---|---|
| Database won't connect | `python.exe test_db_connection.py` |
| Backend won't start | Check port 8000: `Get-NetTCPConnection -LocalPort 8000` |
| API returns 500 | Check backend terminal for error message |
| Frontend shows Network Error | `curl http://localhost:8000/health` |
| ML not analyzing images | `python.exe test_ml_service.py` |
| "Column does not exist" | `python.exe migrate_db.py` |

## Performance Check

```powershell
# Measure report submission time
Measure-Command {
  curl -X POST http://localhost:8000/report `
    -F "latitude=40.7128" `
    -F "longitude=-74.0060" `
    -F "image=@ML/sample_images/pothole1.jfif"
} | Format-Table @{Label="Time (seconds)"; Expression={$_.TotalSeconds}}
```

Expected: 2-10 seconds (depending on if ML is running)

## Environment Variables

**Backend** (`pothole/backend/.env`):
```
DB_USER=postgres
DB_PASSWORD=Preethi@1209
DB_HOST=localhost
DB_PORT=5432
DB_NAME=potholes
ML_INFER_URL=http://localhost:8001/infer
```

**ML** (`ML/.env`):
```
ROBOFLOW_API_KEY=<your_key>
ROBOFLOW_PROJECT_ID=<your_project>
HOST=0.0.0.0
PORT=8001
```

## Next Steps

1. Run: `.\test_all.ps1`
2. Review results
3. Fix any issues
4. Read: `TESTING_GUIDE.md` for details
5. Read: `INTEGRATION_GUIDE.md` for architecture

---

**Quick Reference Card v1.0** | January 31, 2026
