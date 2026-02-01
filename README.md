# Pothole Reporting System - Complete Integration

## Quick Start

### 1. One-Command Start (All Services)

```powershell
cd "p:\Pothole detection"
.\start_all_services.ps1
```

This opens 3 terminal windows and starts:
- Backend (port 8000)
- ML Service (port 8001)
- Frontend (port 5173)

### 2. Manual Start (Separate Terminals)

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

### 3. Open Browser

```
http://localhost:5173
```

## System Architecture

```
┌───────────────────────┐
│   React Frontend      │
│  (localhost:5173)     │
└───────────┬───────────┘
            │
    HTTP API Requests
            │
            ▼
┌───────────────────────┐         ┌─────────────────┐
│  FastAPI Backend      │────────▶│  ML Service     │
│  (localhost:8000)     │ calls   │ (localhost:8001)│
│                       │  /infer │                 │
│ • Authentication      │         │ • Analyzes      │
│ • Report CRUD         │         │   images        │
│ • Image upload        │         │ • Uses Roboflow │
│ • PostgreSQL DB       │         │                 │
└───────────────────────┘         └─────────────────┘
```

## Data Flow

When a user submits a pothole report:

```
1. User uploads image + location + description via Frontend
   ↓
2. Frontend sends POST /report to Backend
   ↓
3. Backend:
   - Saves image to /uploads/{timestamp}_{uuid}.ext
   - Calls ML service /infer with the image
   - ML returns: detections, severity, confidence
   - Backend extracts max severity & avg confidence
   - Geocodes coordinates to area name
   - Stores in PostgreSQL:
     * id, latitude, longitude, area
     * description, image_path, status
     * ml_verified, severity, confidence, detections_count
   ↓
4. Backend returns Report with 201 Created
   ↓
5. Frontend displays success message
   ↓
6. Official can view reports via GET /reports
   - Backend returns reports with ML severity data
   - Frontend displays in dashboard
```

## API Endpoints

### Frontend → Backend

**Authentication**:
- `POST /register` - Create new user (citizen/official)
- `POST /login` - Login, get JWT token

**Reports**:
- `POST /report` - Submit pothole report (with optional image)
- `GET /reports` - Fetch all reports (requires official role)
- `PATCH /reports/{id}` - Update report status
- `DELETE /reports/{id}` - Delete report

**Images**:
- `GET /uploads/{filename}` - Download uploaded image

### Backend → ML Service

**Inference**:
- `POST /infer` - Analyze image, return detections

**Health**:
- `GET /health` - Service status

## Key Features

### Frontend (React + Vite)
- ✅ Citizen: Report potholes with image + location
- ✅ Official: View/manage reports in dashboard
- ✅ JWT authentication with token storage
- ✅ Responsive UI
- ✅ Error handling & loading states
- ❌ Never calls ML service directly
- ❌ No hardcoded URLs

### Backend (FastAPI)
- ✅ User authentication with JWT
- ✅ Image upload to `/uploads` directory
- ✅ Call ML service for image analysis
- ✅ Store ML results: severity, confidence, detection count
- ✅ Reverse geocoding for location names
- ✅ PostgreSQL database with SQLAlchemy ORM
- ✅ CORS enabled for frontend
- ✅ Graceful handling of ML failures
- ✅ Comprehensive error logging
- ✅ Swagger/OpenAPI documentation at `/docs`

### ML Service (FastAPI)
- ✅ Image validation (JPEG, PNG, BMP, GIF, WEBP)
- ✅ Roboflow API integration
- ✅ Pothole detection with confidence scores
- ✅ Severity classification (low/medium/high/critical)
- ✅ Batch processing support
- ✅ Configurable confidence thresholds
- ✅ Demo & production modes
- ✅ Comprehensive logging

## Environment Configuration

### Backend (.env)
Location: `p:\Pothole detection\pothole\backend\.env`

```ini
# Database
DB_USER=postgres
DB_PASSWORD=Preethi@1209
DB_HOST=localhost
DB_PORT=5432
DB_NAME=potholes

# ML Service URL (change if running on different port)
ML_INFER_URL=http://localhost:8001/infer
```

### ML Service (.env)
Location: `p:\Pothole detection\ML\.env`

```ini
# Roboflow API credentials
ROBOFLOW_API_KEY=<your_api_key_here>
ROBOFLOW_PROJECT_ID=<your_project_id_here>
ROBOFLOW_MODEL_VERSION=1

# Service configuration
HOST=0.0.0.0
PORT=8001
DEBUG=false
RUN_MODE=production

# API settings
CONFIDENCE_THRESHOLD=0.5
ROBOFLOW_TIMEOUT=10
```

## Database Schema

### pothole_reports table
```sql
CREATE TABLE pothole_reports (
    id SERIAL PRIMARY KEY,
    latitude FLOAT NOT NULL,
    longitude FLOAT NOT NULL,
    description VARCHAR,
    image_path VARCHAR,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    status VARCHAR DEFAULT 'Pending',
    area VARCHAR,
    
    -- ML Integration Fields
    ml_verified BOOLEAN DEFAULT FALSE,
    severity VARCHAR,  -- 'low', 'medium', 'high', 'critical'
    confidence FLOAT,  -- 0.0 to 1.0
    detections_count INTEGER,
    reported_by_user_id INTEGER
);
```

### users table
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR UNIQUE NOT NULL,
    hashed_password VARCHAR NOT NULL,
    role VARCHAR DEFAULT 'citizen',  -- 'citizen' or 'official'
    is_active BOOLEAN DEFAULT TRUE
);
```

## Troubleshooting

### Services Won't Start

**Backend fails to start**:
```powershell
# Check if port 8000 is already in use
Get-NetTCPConnection -LocalPort 8000 | Stop-Process -Force

# Check PostgreSQL is running
psql -U postgres -d potholes -c "SELECT 1;"
```

**ML Service fails to start**:
```powershell
# Check .env file has ROBOFLOW_API_KEY set
cat "p:\Pothole detection\ML\.env"

# Check port 8001 is available
Get-NetTCPConnection -LocalPort 8001 -ErrorAction SilentlyContinue
```

**Frontend won't start**:
```powershell
cd "p:\Pothole detection\pothole\frontend"
npm install  # Reinstall dependencies
npm run dev
```

### Network Errors from Frontend

**Problem**: "Network Error" when submitting form

**Solutions**:
1. ✅ Verify backend is running: `curl http://localhost:8000/health`
2. ✅ Check browser console (F12) for actual error message
3. ✅ Verify axiosInstance.js has correct baseURL
4. ✅ Clear localStorage: DevTools → Application → Storage → Clear All
5. ✅ Hard refresh frontend: Ctrl+Shift+R

### ML Service Not Analyzing Images

**Problem**: Reports created but severity/confidence are null

**Check**:
1. ✅ ML service is running on port 8001
2. ✅ Backend can reach ML: `curl http://localhost:8001/health`
3. ✅ Check backend logs for: `[INFO] Sending image to ML service...`
4. ✅ Check ML .env has ROBOFLOW_API_KEY set
5. ✅ ML console shows: `Processing inference request...`

### Database Errors

**Problem**: "column does not exist" error

**Solution**: Run migration script:
```powershell
cd "p:\Pothole detection\pothole\backend"
python.exe migrate_db.py
```

## Testing

### 1. Test User Registration

```powershell
curl -X POST http://localhost:8000/register `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "username=testuser&password=testpass123&role=citizen"
```

Expected: `{"message":"User registered successfully","username":"testuser","role":"citizen"}`

### 2. Test Login

```powershell
curl -X POST http://localhost:8000/login `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "username=testuser&password=testpass123"
```

Expected: `{"access_token":"eyJ...","token_type":"bearer"}`

### 3. Test Report Without Image

```powershell
curl -X POST http://localhost:8000/report `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "latitude=40.7128&longitude=-74.0060&description=Test pothole"
```

Expected: 201 Created with report object

### 4. Test Report With Image (ML Analysis)

```powershell
curl -X POST http://localhost:8000/report `
  -F "latitude=40.7128" `
  -F "longitude=-74.0060" `
  -F "description=Big pothole on Main St" `
  -F "image=@ML/sample_images/pothole1.jfif"
```

Expected: 201 Created with ML fields populated:
- `ml_verified`: true
- `severity`: "low", "medium", "high", or "critical"
- `confidence`: 0.0 to 1.0
- `detections_count`: integer

### 5. Test Fetch Reports (Official Role)

First, register as official:
```powershell
curl -X POST http://localhost:8000/register `
  -d "username=official1&password=pass123&role=official"
```

Login and get token:
```powershell
$token = (curl -X POST http://localhost:8000/login `
  -d "username=official1&password=pass123" | ConvertFrom-Json).access_token
```

Fetch reports:
```powershell
curl -X GET "http://localhost:8000/reports" `
  -H "Authorization: Bearer $token"
```

Expected: Array of report objects

## File Structure

```
p:\Pothole detection\
├── INTEGRATION_GUIDE.md          # Detailed architecture & API docs
├── README.md                     # This file
├── start_all_services.ps1        # Start all 3 services at once
│
├── pothole\
│   ├── backend\                  # FastAPI Backend
│   │   ├── main.py              # App entry point
│   │   ├── requirements.txt
│   │   ├── create_db.py
│   │   ├── migrate_db.py
│   │   ├── app\
│   │   │   ├── database.py
│   │   │   ├── models\           # SQLAlchemy models
│   │   │   ├── routes\           # API endpoints
│   │   │   └── utils\            # Helper functions
│   │   └── uploads\              # Uploaded images (auto-created)
│   │
│   └── frontend\                 # React + Vite Frontend
│       ├── index.html
│       ├── package.json
│       ├── vite.config.js
│       ├── src\
│       │   ├── main.jsx
│       │   ├── App.jsx           # Main routes
│       │   ├── api\
│       │   │   └── axiosInstance.js  # Centralized API client
│       │   ├── components\       # React components
│       │   └── pages\            # Page components
│       └── public\
│
└── ML\                           # ML Service (FastAPI)
    ├── main.py                   # FastAPI app
    ├── config.py                 # Environment config
    ├── models.py                 # Request/response models
    ├── utils.py                  # Image processing & Roboflow
    ├── requirements.txt
    ├── .env                      # ROBOFLOW credentials
    └── sample_images\            # Test images
```

## Key Integration Points

### 1. Backend Calls ML Service
**File**: `pothole/backend/app/utils/utils.py`
**Function**: `call_ml_inference(image_path)`
- Sends image to ML `/infer` endpoint
- Extracts: severity, confidence, detections_count
- Returns safe dict even if ML fails

### 2. Backend's /report Endpoint
**File**: `pothole/backend/app/routes/potholes.py`
**Function**: `create_report()`
- Calls `call_ml_inference()` after image save
- Stores ML results in database
- Continues if ML fails (graceful degradation)

### 3. Frontend API Client
**File**: `pothole/frontend/src/api/axiosInstance.js`
- Centralized Axios configuration
- Automatic JWT token injection
- Relative URLs (no hardcoding)

### 4. Frontend Report Form
**File**: `pothole/frontend/src/components/PotholeForm.jsx`
- Submits to `POST /report`
- Uses FormData for multipart upload
- Handles loading/error states

## Production Deployment

When deploying to production:

1. **Update environment variables**:
   - Backend `.env`: database URL, ML service URL
   - ML `.env`: Roboflow API key (use secrets manager)
   - Frontend: Update API base URL if needed

2. **Frontend build**:
   ```powershell
   cd pothole\frontend
   npm run build
   ```

3. **Use production server for backend**:
   ```powershell
   # Instead of uvicorn with --reload
   gunicorn -w 4 -b 0.0.0.0:8000 main:app
   ```

4. **Use production server for ML**:
   - Gunicorn or similar ASGI server
   - Consider load balancing if high volume

5. **Setup PostgreSQL**:
   - Use managed database (AWS RDS, Azure Database)
   - Secure credentials in environment variables

6. **Enable HTTPS**:
   - Use reverse proxy (Nginx, Apache)
   - SSL certificates (Let's Encrypt)

7. **Monitor & Logging**:
   - Application logs to file
   - Database backups
   - ML service monitoring

## Support & Documentation

- **Architecture Details**: See `INTEGRATION_GUIDE.md`
- **API Documentation**: 
  - Backend: http://localhost:8000/docs
  - ML: http://localhost:8001/docs
- **Backend README**: `pothole/backend/README.md`
- **ML README**: `ML/README.md`
- **Frontend README**: `pothole/frontend/README.md`

## Contributing

When modifying any component:

1. **Backend changes**:
   - Update corresponding tests
   - Ensure database migrations are created if schema changes
   - Add/update docstrings

2. **Frontend changes**:
   - Test all components in browser
   - Use centralized `axiosInstance` (no direct fetch)
   - Handle error states

3. **ML changes**:
   - Update response models if changing output format
   - Maintain backward compatibility
   - Document any new parameters

4. **Integration changes**:
   - Test full flow: user registration → login → report → view
   - Test with ML service down
   - Verify database consistency

---

**Last Updated**: January 31, 2026
**Status**: ✅ Fully Integrated (Backend ↔ ML Service ↔ Frontend)
