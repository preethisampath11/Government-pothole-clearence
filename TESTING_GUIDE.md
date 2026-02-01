# Testing Guide

## Quick Test Overview

Three test scripts have been created to verify each component of the system:

1. **Database Connection Test** - Verifies PostgreSQL is configured correctly
2. **Backend API Test** - Tests all REST endpoints
3. **ML Service Test** - Verifies ML service connectivity
4. **Master Test Suite** - Runs all tests in sequence

## Test Files

```
p:\Pothole detection\
├── test_all.ps1                      # Master test suite (PowerShell)
├── pothole/backend/
│   ├── test_db_connection.py         # Database connectivity test
│   └── test_api_endpoints.py         # Backend API endpoints test
└── ML/
    └── test_ml_service.py            # ML service connectivity test
```

## Quick Start - Run All Tests

```powershell
cd "p:\Pothole detection"
.\test_all.ps1
```

This will:
1. Test database connection
2. Test backend API endpoints (requires backend running)
3. Test ML service connectivity (requires ML service running)

## Individual Tests

### 1. Database Connection Test

**File**: `pothole/backend/test_db_connection.py`

**Purpose**: Verify PostgreSQL is running and database schema is correct

**Run**:
```powershell
cd "p:\Pothole detection\pothole\backend"
python.exe test_db_connection.py
```

**What it checks**:
- ✅ PostgreSQL connection
- ✅ Database "potholes" exists
- ✅ Tables exist: `pothole_reports`, `users`
- ✅ Schema columns (including ML columns)
- ✅ Record counts
- ✅ PostgreSQL version

**Expected output**:
```
✅ Connection successful!
✅ Tables found:
   • pothole_reports
   • users
✅ pothole_reports columns:
   • id
   • latitude
   • longitude
   ...
   • ml_verified
   • severity
   • confidence
   • detections_count
✅ All ML integration columns present!
✅ DATABASE CONNECTION TEST COMPLETE
Status: Ready to start backend service
```

**Troubleshooting**:
- **"Connection failed"**: PostgreSQL not running
  ```powershell
  # Verify PostgreSQL
  psql -U postgres
  ```

- **"No tables found"**: Run database creation
  ```powershell
  python.exe create_db.py
  ```

- **"Missing ML columns"**: Run migration
  ```powershell
  python.exe migrate_db.py
  ```

### 2. Backend API Endpoints Test

**File**: `pothole/backend/test_api_endpoints.py`

**Purpose**: Test all REST API endpoints

**Prerequisites**:
- Backend running: `python.exe -m uvicorn main:app --reload --port 8000`
- Database configured
- ML service optional (test will skip ML tests if unavailable)

**Run**:
```powershell
cd "p:\Pothole detection\pothole\backend"
python.exe test_api_endpoints.py
```

**What it tests**:
- ✅ Health check endpoint
- ✅ User registration (citizen and official)
- ✅ Duplicate user prevention
- ✅ User login and JWT token generation
- ✅ Pothole report submission without image
- ✅ Pothole report submission with image
- ✅ Authorization (citizen vs official)
- ✅ Report retrieval (officials only)
- ✅ ML service connectivity
- ✅ Swagger UI documentation

**Expected output** (partial):
```
Testing: Health Check
  GET /health
  Status: 200
  Response: {"status": "ok"}
  ✅ PASSED

Testing: Register Citizen User
  POST /register
  Status: 201
  Response: {"message":"User registered successfully"...}
  ✅ PASSED

...

📊 TEST SUMMARY
Passed: 11
Failed: 0
✅ All tests passed!
```

**Troubleshooting**:
- **"Connection Error: Cannot reach http://localhost:8000"**
  - Backend not running
  - Wrong port configured
  - Firewall blocking

- **"Status: 500 Internal Server Error"**
  - Check backend terminal for error message
  - Verify database is connected
  - Check .env file configuration

- **"Status: 401 Unauthorized"**
  - JWT token invalid or expired
  - Try logging in again

### 3. ML Service Connectivity Test

**File**: `ML/test_ml_service.py`

**Purpose**: Verify ML service is running and can process images

**Prerequisites**:
- ML service running: `python.exe main.py`
- Roboflow API key configured in `.env`
- Test image available: `sample_images/pothole1.jfif`

**Run**:
```powershell
cd "p:\Pothole detection\ML"
python.exe test_ml_service.py
```

**What it checks**:
- ✅ ML service is running on port 8001
- ✅ Health endpoint responds
- ✅ Can process test image
- ✅ Returns proper detection results
- ✅ Swagger UI accessible

**Expected output**:
```
🤖 ML SERVICE CONNECTIVITY TEST

1️⃣  ML Service Connectivity
   URL: http://localhost:8001
   ✅ Service is running (Status: 200)
   Response: {...}

2️⃣  Inference Endpoint Test
   Sending image: pothole1.jfif
   ✅ Inference successful (Status: 200)
   
   Results:
      • Success: true
      • Detections: 2
      • Detections found:
        - Detection 1:
          Confidence: 0.876
          Severity: high
        - Detection 2:
          Confidence: 0.654
          Severity: medium
      • Processing time: 2345.1ms

✅ ML SERVICE TEST COMPLETE
Status: ML service is ready
```

**Troubleshooting**:
- **"Cannot connect to ML service at http://localhost:8001"**
  - ML service not running
  - Wrong port configured
  - Firewall blocking

- **"ROBOFLOW_API_KEY not configured"**
  - Check ML/.env file
  - Ensure ROBOFLOW_API_KEY is set
  - Verify it's not empty

- **Request timeout**
  - Roboflow API is slow
  - ML service is processing
  - Try again or increase timeout

## Master Test Suite

**File**: `test_all.ps1`

**Purpose**: Run all tests in sequence with user prompts

**Run**:
```powershell
cd "p:\Pothole detection"
.\test_all.ps1
```

**Workflow**:
1. Runs database connection test
2. Prompts user to start backend if not running
3. Runs backend API test
4. Prompts user to start ML service if not running
5. Runs ML service test
6. Displays summary

**Example**:
```
🧪 POTHOLE REPORTING SYSTEM - MASTER TEST SUITE

TEST 1️⃣  Database Connection
================================================
Running: python.exe test_db_connection.py

[database test output...]

✅ Database test PASSED

Press any key to continue to Backend API test...
[user presses key]

TEST 2️⃣  Backend API Endpoints
================================================
⚠️  Make sure backend is running:
   python.exe -m uvicorn main:app --reload --port 8000

Press Enter when backend is ready...
[user presses Enter]

Running: python.exe test_api_endpoints.py

[API test output...]

📊 TEST SUITE SUMMARY
Passed: 3
Failed: 0
✅ All tests passed! System is ready.
```

## Common Issues & Solutions

### Issue: "Cannot connect to database"
**Cause**: PostgreSQL not running
**Solution**:
```powershell
# Windows - Start PostgreSQL service
net start postgresql-x64-14

# Or verify it's running
psql -U postgres -d postgres -c "SELECT 1;"
```

### Issue: "Column 'ml_verified' does not exist"
**Cause**: Database schema not migrated
**Solution**:
```powershell
cd "p:\Pothole detection\pothole\backend"
python.exe migrate_db.py
```

### Issue: "Backend returns 500 Internal Server Error"
**Cause**: Various backend issues
**Solution**:
1. Check backend terminal for error traceback
2. Verify `.env` file has correct credentials
3. Verify database connection
4. Check all dependencies installed: `pip install -r requirements.txt`

### Issue: "Frontend shows 'Network Error'"
**Cause**: Backend not responding
**Solution**:
1. Verify backend is running: `curl http://localhost:8000/health`
2. Check firewall allows localhost:8000
3. Check backend logs for errors
4. Clear browser cache: F12 → Application → Clear All

### Issue: "ML service timeout or unreachable"
**Cause**: ML not running or Roboflow slow
**Solution**:
1. Start ML service: `python.exe main.py`
2. Check Roboflow API key is valid
3. Check internet connection
4. Check firewall allows localhost:8001

## Advanced Testing

### Manual cURL Tests

**Test health endpoint**:
```powershell
curl http://localhost:8000/health
```

**Register user**:
```powershell
curl -X POST http://localhost:8000/register `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "username=testuser&password=pass123&role=citizen"
```

**Submit report**:
```powershell
curl -X POST http://localhost:8000/report `
  -F "latitude=40.7128" `
  -F "longitude=-74.0060" `
  -F "description=Test pothole" `
  -F "image=@ML/sample_images/pothole1.jfif"
```

**Check database**:
```powershell
psql -U postgres -d potholes -c "
  SELECT id, latitude, longitude, ml_verified, severity, confidence 
  FROM pothole_reports 
  ORDER BY created_at DESC 
  LIMIT 5;"
```

### Browser Developer Tools Testing

1. Open http://localhost:5173
2. Press F12 to open Developer Tools
3. Go to Network tab
4. Submit form
5. Check requests:
   - Should see POST /register
   - Should see POST /login
   - Should see POST /report
   - All should return 2xx status codes

## Performance Testing

### Measure API Response Time

```powershell
# Time a report submission
Measure-Command {
  curl -X POST http://localhost:8000/report `
    -F "latitude=40.7128" `
    -F "longitude=-74.0060" `
    -F "image=@ML/sample_images/pothole1.jfif"
} | Select-Object TotalSeconds
```

Expected times:
- Without image: < 500ms
- With image but ML down: < 2 seconds
- With image and ML: 2-10 seconds

## Continuous Testing

### Watch Mode (During Development)

Run tests while making code changes:

```powershell
# Terminal 1: Backend
cd "p:\Pothole detection\pothole\backend"
python.exe -m uvicorn main:app --reload --port 8000

# Terminal 2: ML
cd "p:\Pothole detection\ML"
python.exe main.py

# Terminal 3: Run tests periodically
while ($true) {
  python.exe test_api_endpoints.py
  Write-Host "Waiting 30 seconds before next test..."
  Start-Sleep -Seconds 30
}
```

## Test Reports

After running tests, create a report:

```powershell
# Save output to file
.\test_all.ps1 | Tee-Object test_report.txt

# View report
Get-Content test_report.txt
```

## Deployment Readiness Checklist

Before deploying to production, ensure:

- [ ] All tests pass
- [ ] Database is optimized (indexes, backups)
- [ ] Backend has no errors in logs
- [ ] ML service runs reliably
- [ ] Frontend builds successfully: `npm run build`
- [ ] Environment variables are secure
- [ ] API rate limiting configured
- [ ] Error monitoring setup
- [ ] Database backups automated
- [ ] Load testing passed

## Support

For issues running tests:
1. Check test script output for detailed errors
2. Read error messages carefully - they suggest solutions
3. Check component-specific README files
4. Review terminal logs from running services
5. Verify environment variables are set correctly

---

**Last Updated**: January 31, 2026
**Test Suite Version**: 1.0
