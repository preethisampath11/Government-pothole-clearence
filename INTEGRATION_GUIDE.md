# Pothole Reporting System - Integration Guide

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (React + Vite)                  │
│                   http://localhost:5173                     │
└────────────────────────────┬────────────────────────────────┘
                             │
                    (HTTP Requests)
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                 BACKEND (FastAPI)                            │
│               http://localhost:8000                         │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ Routes:                                             │   │
│  │ - POST /register       → User registration         │   │
│  │ - POST /login          → JWT token generation      │   │
│  │ - POST /report         → Create pothole report     │   │
│  │ - GET /reports         → Fetch reports (official)  │   │
│  │ - PATCH /reports/{id}  → Update report status      │   │
│  │ - GET /uploads/{file}  → Serve uploaded images     │   │
│  └─────────────────────────────────────────────────────┘   │
│                         │                                   │
│              (calls ML service with image)                  │
│                         │                                   │
└─────────────────────────┼───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              ML SERVICE (FastAPI)                            │
│            http://localhost:8001                            │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ Routes:                                             │   │
│  │ - POST /infer      → Analyze image, detect potholes│   │
│  │ - POST /batch_infer → Batch processing             │   │
│  │ - GET /health      → Health check                  │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│              Uses: Roboflow API (via env var)              │
└─────────────────────────────────────────────────────────────┘
```

## Data Flow: Creating a Pothole Report

```
1. User (Frontend)
   └─> Uploads image, location, description
       └─> POST /report

2. Backend receives request
   ├─> Save image to /uploads/{timestamp}_{uuid}.ext
   ├─> Call ML service: POST /infer with image
   │   ├─> ML analyzes image with Roboflow
   │   ├─> Returns: detections, severity, confidence
   │   └─> Backend extracts: max_severity, avg_confidence, count
   ├─> Reverse geocode coordinates → area name
   └─> Store in database:
       ├─> latitude, longitude, area
       ├─> description, image_path, status
       ├─> ml_verified, severity, confidence, detections_count
       └─> created_at timestamp

3. Backend returns Report (201 Created)
   └─> Frontend displays confirmation

4. Official (Frontend)
   └─> Fetches /reports
       ├─> Backend returns all reports with ML data
       └─> Frontend displays reports with severity badge
```

## Component Responsibilities

### Frontend (React + Vite)
**Location**: `p:\Pothole detection\pothole\frontend\`

**Responsibilities**:
- ✅ User interface for reporting potholes
- ✅ Display reports to officials
- ✅ Call backend API endpoints
- ❌ DO NOT call ML service directly
- ❌ DO NOT use API keys (keep in backend/ML only)

**Key Files**:
- `src/api/axiosInstance.js` - Centralized API client
- `src/components/PotholeForm.jsx` - Report submission form
- `src/components/Dashboard.jsx` - Official report viewer
- `src/pages/OfficialLogin.jsx` - Authentication

### Backend (FastAPI)
**Location**: `p:\Pothole detection\pothole\backend\`

**Responsibilities**:
- ✅ User authentication (JWT tokens)
- ✅ Report CRUD operations
- ✅ Image upload & storage
- ✅ Call ML service when image is uploaded
- ✅ Store ML results in database
- ✅ Serve uploaded images to frontend
- ✅ Handle failures gracefully (continue if ML fails)

**Key Files**:
- `main.py` - FastAPI app setup, route mounting
- `app/routes/potholes.py` - Report endpoints
- `app/routes/auth.py` - Authentication endpoints
- `app/utils/utils.py` - Image save, geolocation, **ML integration**
- `app/database.py` - PostgreSQL connection
- `app/models/` - Database models

### ML Service (FastAPI)
**Location**: `p:\Pothole detection\ML\`

**Responsibilities**:
- ✅ Receive images from backend
- ✅ Analyze images with Roboflow API
- ✅ Return detections, severity, confidence scores
- ❌ Never expose to frontend
- ❌ Never receive requests from frontend

**Key Files**:
- `main.py` - FastAPI app with /infer endpoint
- `config.py` - Environment variables (ROBOFLOW_API_KEY, etc.)
- `models.py` - Request/response schemas
- `utils.py` - Image validation, Roboflow integration

**Environment Variables** (`.env`):
```
ROBOFLOW_API_KEY=<your_api_key>
ROBOFLOW_PROJECT_ID=<your_project_id>
ROBOFLOW_MODEL_VERSION=1
```

## Setup Instructions

### 1. Install Dependencies

**Backend**:
```powershell
cd "p:\Pothole detection\pothole\backend"
pip install -r requirements.txt
```

**Frontend**:
```powershell
cd "p:\Pothole detection\pothole\frontend"
npm install
```

**ML Service**:
```powershell
cd "p:\Pothole detection\ML"
pip install -r requirements.txt
```

### 2. Environment Configuration

**Backend** (`p:\Pothole detection\pothole\backend\.env`):
```
# Database
DB_USER=postgres
DB_PASSWORD=Preethi@1209
DB_HOST=localhost
DB_PORT=5432
DB_NAME=potholes

# ML Service (must match ML service port)
ML_INFER_URL=http://localhost:8001/infer
```

**ML Service** (`p:\Pothole detection\ML\.env`):
```
ROBOFLOW_API_KEY=<get_from_roboflow>
ROBOFLOW_PROJECT_ID=<get_from_roboflow>
ROBOFLOW_MODEL_VERSION=1
HOST=0.0.0.0
PORT=8001
DEBUG=false
RUN_MODE=production
```

### 3. Database Setup

```powershell
cd "p:\Pothole detection\pothole\backend"

# Create initial schema
python.exe create_db.py

# Add ML integration columns (if needed)
python.exe migrate_db.py
```

### 4. Start Services (in separate terminals)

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

### 5. Verify Services are Running

```powershell
# Backend health check
curl http://localhost:8000/health

# ML service health check
curl http://localhost:8001/health

# Frontend
Open http://localhost:5173 in browser
```

## API Reference

### Backend Endpoints

#### Authentication
```
POST /register
  Form: username, password, role (optional: "citizen" or "official")
  Returns: {message, username, role}

POST /login
  Form: username, password
  Returns: {access_token, token_type}
```

#### Pothole Reports
```
POST /report
  Form: latitude, longitude, description (optional), image (optional)
  Returns: {id, latitude, longitude, area, description, status, image_path, 
            ml_verified, severity, confidence, detections_count}

GET /reports?skip=0&limit=100
  Header: Authorization: Bearer {access_token}
  Returns: [{id, area, description, status, created_at, severity, confidence}]

PATCH /reports/{id}
  Form: new_status
  Header: Authorization: Bearer {access_token}
  Returns: Updated report object

DELETE /reports/{id}
  Header: Authorization: Bearer {access_token}
  Returns: 204 No Content
```

#### Image Serving
```
GET /uploads/{filename}
  Returns: Image file (JPEG, PNG, etc.)
```

### ML Service Endpoints

```
POST /infer
  File: image
  Optional Form: confidence_threshold (0-1), severity_filter (string)
  Returns: {
    success: bool,
    detections_count: int,
    detections: [{class_name, confidence, severity, bbox}],
    image_info: {width, height, area},
    processing_time_ms: float
  }

GET /health
  Returns: {status, model_info}
```

## Error Handling

### Graceful Failures

The system is designed to continue operating even if components fail:

| Failure Scenario | Behavior |
|---|---|
| ML service down | Report created without ML data (severity, confidence, detections_count = null) |
| Geolocation API down | Report created with area = "Unknown area" |
| Image save fails | Report created without image |
| Database error | User gets 500 error, database session is rolled back |

### Frontend Error States

- **Network Error**: Backend unreachable
  - Fix: Verify backend is running on port 8000
  
- **Unauthorized (401)**: Invalid/expired JWT token
  - Fix: Login again to get new token
  
- **Not Found (404)**: Endpoint doesn't exist
  - Fix: Verify backend routes are correctly registered
  
- **Internal Server Error (500)**: Backend error
  - Fix: Check backend terminal for detailed error logs

## Troubleshooting

### Port Conflicts
```powershell
# Check if port 8000 is in use
Get-NetTCPConnection -LocalPort 8000

# Kill process using port 8000 (replace PID)
Stop-Process -Id <PID> -Force
```

### Database Connection Errors
```powershell
# Verify PostgreSQL is running
psql -U postgres -d potholes -c "SELECT 1;"

# Check connection string in app/database.py
```

### ML Service Not Responding
```powershell
# Check ML service is running on port 8001
curl http://localhost:8001/health

# Check ML environment variables in .env
cat "p:\Pothole detection\ML\.env"
```

### CORS Errors
- Backend has `allow_origins=["*"]` configured
- Frontend uses relative API URLs (e.g., `/report` not `http://...`)
- Check axiosInstance.js configuration

## Development Notes

### Adding New Features

1. **Backend endpoint**:
   - Add route in `app/routes/`
   - Update database models if needed
   - Add error handling with try/except

2. **Frontend integration**:
   - Use centralized `axiosInstance` from `src/api/`
   - Use relative URLs (e.g., `/report`)
   - Handle loading and error states

3. **ML enhancement**:
   - Update `ML/utils.py` functions
   - Update response models in `ML/models.py`
   - Ensure backward compatibility

### Testing

**Test report submission with ML**:
```powershell
curl -X POST http://localhost:8000/report `
  -F "latitude=40.7128" `
  -F "longitude=-74.0060" `
  -F "description=Test pothole" `
  -F "image=@ML/sample_images/pothole1.jfif;type=image/jpeg"
```

**Check database**:
```powershell
psql -U postgres -d potholes -c "
  SELECT id, latitude, longitude, area, ml_verified, severity, confidence, detections_count 
  FROM pothole_reports 
  ORDER BY created_at DESC 
  LIMIT 5;"
```

## Deployment Checklist

- [ ] Database created and migrated
- [ ] Backend `.env` configured with database credentials
- [ ] ML service `.env` configured with Roboflow API key
- [ ] Backend running on port 8000
- [ ] ML service running on port 8001
- [ ] Frontend running on port 5173
- [ ] CORS headers verified
- [ ] Tested: Register user
- [ ] Tested: Login and get JWT token
- [ ] Tested: Submit report without image
- [ ] Tested: Submit report with image (with ML)
- [ ] Tested: View reports as official
- [ ] Tested: ML service down (report still created)

## Architecture Decisions

### Why This Structure?

1. **Separate ML Service**:
   - Decoupling: ML can be deployed independently
   - Scalability: Run multiple ML replicas if needed
   - Safety: API keys kept in ML service only

2. **Backend-Only ML Calls**:
   - Prevents frontend from directly accessing ML API
   - Allows backend to add caching, rate limiting, queuing
   - Better error handling and logging

3. **Graceful ML Failures**:
   - System continues if ML is unavailable
   - Reports stored without ML data (severity, confidence null)
   - Officials can manually verify potholes later

4. **Centralized Axios**:
   - Single source of truth for API configuration
   - Consistent error handling across frontend
   - Easy to change backend URL (environment variable)

### Why Not...

- ❌ Merge ML into backend: Violates single responsibility principle
- ❌ Call ML from frontend: Exposes API keys, breaks if backend unavailable
- ❌ Require ML for report creation: Makes system fragile
- ❌ Use hardcoded URLs: Makes deployment difficult

## Support

For issues or questions:

1. Check backend terminal for error logs
2. Check frontend browser console (F12)
3. Check ML service terminal for inference errors
4. Verify all three services are running on correct ports
5. Verify environment variables are set correctly
