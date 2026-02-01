# Integration Verification Checklist

## Pre-Flight Checks (Before Starting Services)

### Database
- [ ] PostgreSQL running on localhost:5432
- [ ] Database "potholes" exists
- [ ] Tables created: `pothole_reports`, `users`
- [ ] ML columns exist: `ml_verified`, `severity`, `confidence`, `detections_count`

```powershell
# Verify database
psql -U postgres -d potholes -c "SELECT table_name FROM information_schema.tables WHERE table_schema='public';"
```

### Backend
- [ ] `pothole/backend/` directory exists
- [ ] `app/` subdirectory with models, routes, utils
- [ ] `requirements.txt` installed via pip
- [ ] `.env` file exists with:
  - [ ] DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME
  - [ ] ML_INFER_URL=http://localhost:8001/infer

```powershell
# Verify backend setup
cd "p:\Pothole detection\pothole\backend"
cat .env
python.exe -c "import fastapi; print('FastAPI installed')"
```

### ML Service
- [ ] `ML/` directory exists
- [ ] `main.py`, `config.py`, `models.py`, `utils.py` present
- [ ] `requirements.txt` installed
- [ ] `.env` file exists with:
  - [ ] ROBOFLOW_API_KEY (non-empty)
  - [ ] ROBOFLOW_PROJECT_ID (non-empty)
  - [ ] PORT=8001

```powershell
# Verify ML setup
cd "p:\Pothole detection\ML"
cat .env
python.exe -c "import requests; print('Requests installed')"
```

### Frontend
- [ ] `pothole/frontend/` directory exists
- [ ] `src/` subdirectory present
- [ ] `node_modules/` exists or run `npm install`
- [ ] `src/api/axiosInstance.js` uses relative URLs

```powershell
# Verify frontend setup
cd "p:\Pothole detection\pothole\frontend"
npm list | head -20
```

## Service Startup Verification

### 1. Backend Service Check

```powershell
# In Backend Terminal:
# Should show: "Uvicorn running on http://0.0.0.0:8000"
# Should show: "Application startup complete"

# In PowerShell (separate terminal):
curl http://localhost:8000/health
# Expected response: {"status":"ok"}

curl http://localhost:8000/docs
# Expected: Swagger UI loads (200 OK)
```

**Checklist**:
- [ ] No "Address already in use" error
- [ ] No "Failed to connect to database" error
- [ ] Health endpoint responds
- [ ] Swagger UI accessible

### 2. ML Service Check

```powershell
# In ML Terminal:
# Should show service starting
# Should show "Roboflow API Key validated" or similar

# In PowerShell (separate terminal):
curl http://localhost:8001/health
# Expected: Service health response

# Test inference (requires test image)
curl -X POST http://localhost:8001/infer `
  -F "file=@ML/sample_images/pothole1.jfif"
# Expected: 200 OK with inference results
```

**Checklist**:
- [ ] No "ROBOFLOW_API_KEY not configured" error
- [ ] No "Address already in use" error
- [ ] Health endpoint responds
- [ ] Can process test images

### 3. Frontend Service Check

```powershell
# In Frontend Terminal:
# Should show: "Local: http://localhost:5173"
# Should show: "ready in XXX ms"

# In Browser:
# Navigate to: http://localhost:5173
# Should show: Pothole reporting form and/or dashboard
```

**Checklist**:
- [ ] No build errors
- [ ] No "Port 5173 already in use" error
- [ ] Page loads in browser
- [ ] Forms and buttons visible

## Integration Flow Testing

### Test 1: Register User (No ML required)

```powershell
curl -X POST http://localhost:8000/register `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "username=citizen1&password=citizen123&role=citizen"
```

**Expected**:
- [ ] Status 201 Created
- [ ] Response: `{"message":"User registered successfully","username":"citizen1","role":"citizen"}`

### Test 2: Register Official User

```powershell
curl -X POST http://localhost:8000/register `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "username=official1&password=official123&role=official"
```

**Expected**:
- [ ] Status 201 Created
- [ ] Response contains role="official"

### Test 3: Login User

```powershell
$response = curl -X POST http://localhost:8000/login `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "username=citizen1&password=citizen123"

# Extract token
$token = ($response | ConvertFrom-Json).access_token
echo $token
```

**Expected**:
- [ ] Status 200 OK
- [ ] Response contains `access_token` (long JWT string)
- [ ] Response contains `token_type: "bearer"`

### Test 4: Submit Report Without Image (ML Skipped)

```powershell
curl -X POST http://localhost:8000/report `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "latitude=40.7128&longitude=-74.0060&description=Test+pothole"
```

**Expected**:
- [ ] Status 201 Created
- [ ] Response includes:
  - [ ] id (integer)
  - [ ] latitude: 40.7128
  - [ ] longitude: -74.0060
  - [ ] area: "Manhattan, New York" (or "Unknown area")
  - [ ] description: "Test pothole"
  - [ ] status: "Pending"
  - [ ] image_path: null
  - [ ] ml_verified: false
  - [ ] severity: null
  - [ ] confidence: null
  - [ ] detections_count: null

**Backend Terminal Output**:
- [ ] `[INFO] Image upload skipped: no image provided`
- [ ] `[INFO] Report created successfully: ID=<number>`

### Test 5: Submit Report WITH Image (ML Analysis)

```powershell
curl -X POST http://localhost:8000/report `
  -F "latitude=40.7128" `
  -F "longitude=-74.0060" `
  -F "description=Pothole on Main St" `
  -F "image=@ML/sample_images/pothole1.jfif;type=image/jpeg"
```

**Expected**:
- [ ] Status 201 Created
- [ ] Response includes:
  - [ ] id (integer, different from test 4)
  - [ ] image_path: "uploads/20260131_HHMMSS_<random>.jfif"
  - [ ] ml_verified: true
  - [ ] severity: "low" | "medium" | "high" | "critical"
  - [ ] confidence: 0.0 to 1.0 (float)
  - [ ] detections_count: integer >= 0

**Backend Terminal Output**:
- [ ] `[INFO] Image saved successfully: uploads/...`
- [ ] `[INFO] Sending image to ML service at http://localhost:8001/infer...`
- [ ] `[INFO] ML inference successful: X detections, max severity=high, avg confidence=0.XX`
- [ ] `[INFO] Report created successfully: ID=X, ... MLVerified=True, MLSeverity=high`

**ML Service Terminal Output**:
- [ ] `INFO:    Processing inference request for file: pothole1.jfif`
- [ ] `INFO:    Sending image to Roboflow API...`
- [ ] `INFO:    Roboflow response: X detections found`

### Test 6: Fetch Reports (Official Only)

```powershell
# Login as official
$response = curl -X POST http://localhost:8000/login `
  -d "username=official1&password=official123"
$token = ($response | ConvertFrom-Json).access_token

# Fetch reports
curl -X GET "http://localhost:8000/reports?skip=0&limit=100" `
  -H "Authorization: Bearer $token"
```

**Expected**:
- [ ] Status 200 OK
- [ ] Response is array of reports
- [ ] Each report includes: id, area, description, status, created_at, severity, confidence

**If token invalid**:
- [ ] Status 401 Unauthorized
- [ ] Message: "Not authenticated"

### Test 7: Unauthorized Access (Citizen Can't View Reports)

```powershell
# Login as citizen
$response = curl -X POST http://localhost:8000/login `
  -d "username=citizen1&password=citizen123"
$token = ($response | ConvertFrom-Json).access_token

# Try to fetch reports
curl -X GET "http://localhost:8000/reports" `
  -H "Authorization: Bearer $token"
```

**Expected**:
- [ ] Status 403 Forbidden
- [ ] Message: "Only officials can view reports"

### Test 8: ML Service Failure Handling

```powershell
# Stop ML service (close terminal or kill process)
# Get-Process -Name python | Where-Object {...} | Stop-Process

# Submit report with image
curl -X POST http://localhost:8000/report `
  -F "latitude=40.7128" `
  -F "longitude=-74.0060" `
  -F "image=@ML/sample_images/pothole1.jfif"
```

**Expected**:
- [ ] Status 201 Created (NOT 500 error!)
- [ ] Report created successfully
- [ ] Response includes:
  - [ ] image_path: valid path
  - [ ] ml_verified: false (or error, not null)
  - [ ] severity: null
  - [ ] confidence: null
  - [ ] detections_count: null

**Backend Terminal Output**:
- [ ] `[WARNING] Cannot connect to ML service at http://localhost:8001/infer`
- [ ] `[INFO] Report created successfully: ID=X, ... MLVerified=False`

## Frontend Integration Testing

### Test 9: Frontend Form Submission

1. Open http://localhost:5173 in browser
2. Clear browser storage: F12 → Application → Clear All
3. Fill form:
   - Location: "Central Park"
   - Description: "Large crater in road"
   - Image: Select pothole1.jfif
4. Submit form

**Expected**:
- [ ] No network errors
- [ ] Success message: "✅ Thank you! Report submitted."
- [ ] Form clears after submission
- [ ] Image preview visible

**Browser Console (F12)**:
- [ ] No errors (red messages)
- [ ] Network tab shows POST /report → 201 Created

### Test 10: Official Dashboard

1. Click "Official Login" or navigate to /official-login
2. Login with official1 / official123
3. Should redirect to /dashboard

**Expected**:
- [ ] Dashboard loads
- [ ] Reports visible in list
- [ ] Each report shows:
  - [ ] Location
  - [ ] Description
  - [ ] Status badge
  - [ ] Severity badge (if ML data available)
  - [ ] Confidence score
- [ ] Can click report to view details
- [ ] Can click image to view full size

## Database Verification

```powershell
# Connect to PostgreSQL
psql -U postgres -d potholes

# Check all reports
SELECT id, latitude, longitude, area, ml_verified, severity, confidence, detections_count, created_at 
FROM pothole_reports 
ORDER BY created_at DESC;

# Check users
SELECT id, username, role FROM users;

# Check image files exist
ls p:\Pothole detection\pothole\backend\uploads\
```

**Expected**:
- [ ] Multiple pothole_reports entries
- [ ] ML fields populated for reports with images
- [ ] Image files exist in uploads directory
- [ ] Timestamps reasonable

## Performance Checks

```powershell
# Measure image upload time
Measure-Command {
  curl -X POST http://localhost:8000/report `
    -F "latitude=40.7128" `
    -F "longitude=-74.0060" `
    -F "image=@ML/sample_images/pothole1.jfif"
}
```

**Expected**:
- [ ] Response time: < 10 seconds (if ML working)
- [ ] Response time: < 2 seconds (if ML unavailable)
- [ ] No timeout errors

## Final Checklist

### All Services Running
- [ ] Backend: http://localhost:8000/health → 200 OK
- [ ] ML: http://localhost:8001/health → 200 OK
- [ ] Frontend: http://localhost:5173 → Page loads

### Database
- [ ] PostgreSQL running and accessible
- [ ] Schema correct with ML columns
- [ ] Tables have data from tests

### API Functions
- [ ] Registration works
- [ ] Login generates valid JWT
- [ ] Report submission works (with and without image)
- [ ] Report retrieval works (officials only)
- [ ] ML analysis runs when image provided
- [ ] System continues if ML fails

### User Experience
- [ ] Frontend forms submit without errors
- [ ] Error messages are user-friendly
- [ ] Loading states visible during requests
- [ ] No hardcoded URLs in frontend
- [ ] No API keys visible in frontend

### Error Handling
- [ ] Invalid credentials → 401 Unauthorized
- [ ] Unauthorized role → 403 Forbidden
- [ ] Missing required fields → 422 Validation Error
- [ ] Duplicate username → 409 Conflict
- [ ] ML failure → Report still created
- [ ] Geolocation failure → area = "Unknown area"

## Sign-Off

**Date**: _______________
**Tester**: _______________
**Status**: ☐ PASSED ☐ FAILED

**Issues Found**:
```
[List any failed tests or issues here]
```

**Next Steps**:
- [ ] Deploy to production
- [ ] Monitor error logs
- [ ] Collect user feedback
- [ ] Plan improvements

---

**Integration Test Suite**: COMPLETE
**All tests passed**: ✅ / ❌
