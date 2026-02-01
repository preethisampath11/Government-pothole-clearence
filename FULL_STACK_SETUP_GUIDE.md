# Full-Stack Pothole Reporting Application - Local Setup Guide

## Prerequisites
- ✅ PostgreSQL installed and running on `localhost:5432`
- ✅ Python 3.11+ installed
- ✅ Node.js and npm installed
- ✅ Backend dependencies already installed
- ✅ Frontend dependencies already installed
- ✅ Database tables created

---

## 📋 Overview

This guide covers running the complete stack locally:
- **Backend**: FastAPI on http://localhost:8000
- **Frontend**: React (Vite) on http://localhost:5173
- **API Docs**: Swagger UI on http://localhost:8000/docs

You'll need **two terminal windows** open simultaneously.

---

# TERMINAL 1: BACKEND SETUP & RUN

## Step 1: Navigate to Backend Directory

```powershell
cd "p:\Pothole detection\pothole\backend"
```

Expected output:
```
PS P:\Pothole detection\pothole\backend>
```

---

## Step 2: Verify Database Configuration

Check that `app/database.py` has the correct PostgreSQL credentials:

```powershell
type app/database.py | Select-String "DB_"
```

Expected output:
```
DB_USER = "postgres"
DB_PASSWORD = "Preethi@1209"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "potholes"
```

✅ If credentials differ, update `app/database.py` before proceeding.

---

## Step 3: Verify Database Tables

Initialize database tables (only needed if not done before):

```powershell
python.exe create_db.py
```

Expected output:
```
✅ Database 'potholes' already exists.

Creating ALL tables...
✅ Done! Tables created successfully.
```

---

## Step 4: Start the FastAPI Backend Server

```powershell
python.exe -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Expected output:
```
INFO:     Will watch for changes in these directories: ['P:\\Pothole detection\\pothole\\backend']
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [XXXX] using StatReload
INFO:     Started server process [XXXX]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

✅ **Backend is now running!**

---

## Step 5: Verify Backend is Working

Open a new terminal (keep this one running) and test:

```powershell
# Test health endpoint
curl http://localhost:8000/health

# Expected: {"status":"ok"}
```

Or open browser to: **http://localhost:8000/docs**

You should see:
- ✅ Swagger UI with all API endpoints
- ✅ `/health` endpoint listed
- ✅ `/api/register`, `/api/login` endpoints
- ✅ `/api/report`, `/api/reports` endpoints

---

# TERMINAL 2: FRONTEND SETUP & RUN

## Step 1: Open New Terminal

Open a **new PowerShell window** (keep Terminal 1 running in background)

---

## Step 2: Navigate to Frontend Directory

```powershell
cd "p:\Pothole detection\pothole\frontend"
```

Expected output:
```
PS P:\Pothole detection\pothole\frontend>
```

---

## Step 3: Install Frontend Dependencies

```powershell
npm install
```

Expected output (if already installed):
```
up to date, audited 294 packages in 7s
```

---

## Step 4: Start React Development Server

```powershell
npm run dev
```

Expected output:
```
  VITE v5.X.X  ready in XXX ms

  ➜  Local:   http://localhost:5173/
  ➜  press h + enter to show help
```

✅ **Frontend is now running!**

---

## Step 5: Access Frontend

Open browser to: **http://localhost:5173**

You should see:
- ✅ Pothole reporting form ("Report a Pothole")
- ✅ Location permission prompt
- ✅ Image upload button
- ✅ Submit button

---

# 🔗 INTEGRATION VERIFICATION

## Test 1: Health Check

```powershell
# In Terminal 2, test backend health
curl http://localhost:8000/health

# Expected: {"status":"ok"}
```

✅ Backend responding

---

## Test 2: User Registration

Open **http://localhost:8000/docs** in browser:

1. Scroll to **POST /api/register**
2. Click **"Try it out"**
3. Enter:
   ```
   username: testuser
   password: password123
   role: citizen
   ```
4. Click **"Execute"**

Expected Response (201):
```json
{
  "message": "User registered successfully",
  "username": "testuser",
  "role": "citizen"
}
```

✅ Registration working

---

## Test 3: User Login

1. Scroll to **POST /api/login**
2. Click **"Try it out"**
3. Enter:
   ```
   username: testuser
   password: password123
   ```
4. Click **"Execute"**

Expected Response (200):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

✅ Login working - **copy the access_token**

---

## Test 4: Submit Pothole Report

1. Go to **http://localhost:5173** in browser
2. Click **"Upload or Take Photo"**
3. Select any image file from your computer
4. Enter description: "Test pothole"
5. Click **"Submit Report"**

Expected behavior:
- ✅ Browser requests location permission (allow it)
- ✅ Image uploads to backend
- ✅ Success message: "✅ Thank you! Report submitted."
- ✅ Form clears

Check backend logs (Terminal 1):
```
INFO:     POST /api/report HTTP/1.1" 201 Created
```

✅ Report submission working - **NO CORS ERRORS**

---

## Test 5: View Reports (Official User)

1. Create official user via Swagger:
   - **POST /api/register**
   - username: `official1`
   - password: `password123`
   - role: `official`

2. Login as official:
   - **POST /api/login**
   - Use official1 credentials
   - Copy the `access_token`

3. View all reports:
   - **GET /api/reports**
   - Click **"Authorize"** button
   - Paste: `Bearer {access_token}`
   - Click **"Execute"**

Expected Response (200):
```json
[
  {
    "id": 1,
    "latitude": 40.7128,
    "longitude": -74.0060,
    "area": "New York",
    "description": "Test pothole",
    "status": "Pending",
    "image_path": "uploads/20260131_143022_a7f4c3e1.jpg",
    "created_at": "2026-01-31T14:30:22..."
  }
]
```

✅ Report retrieval working
✅ Official authorization working

---

## Test 6: Check CORS Configuration

Open browser Developer Tools (F12) → Console

Navigate through the app and check:
- ✅ No `CORS policy` errors
- ✅ Network tab shows successful requests to `http://localhost:8000`
- ✅ Requests include proper `Authorization: Bearer` headers

---

# ✅ FULL INTEGRATION CHECKLIST

- [ ] Backend running on http://localhost:8000
- [ ] Frontend running on http://localhost:5173
- [ ] Health check returns `{"status":"ok"}`
- [ ] User registration works
- [ ] User login returns JWT token
- [ ] Pothole report submits without CORS errors
- [ ] Reports can be retrieved by official users
- [ ] Image upload creates unique filenames
- [ ] Geolocation works (or defaults to "Unknown area")
- [ ] No console errors in browser DevTools

---

# 🛑 STOPPING THE SERVERS

## Stop Backend (Terminal 1)
```powershell
Ctrl + C
```

## Stop Frontend (Terminal 2)
```powershell
Ctrl + C
```

---

# 🔧 TROUBLESHOOTING

## Backend won't start

**Error: "Could not import module 'app.main'"**
- Ensure you're in `/pothole/backend` directory
- Run: `python.exe -m uvicorn main:app --reload` (not `app.main`)

**Error: "Database 'potholes' does not exist"**
- Run: `python.exe create_db.py`
- Verify PostgreSQL is running

**Error: "Port 8000 already in use"**
```powershell
# Use different port
python.exe -m uvicorn main:app --reload --port 8001
```

---

## Frontend won't start

**Error: "Port 5173 already in use"**
```powershell
# Use different port
npm run dev -- --port 5174
```

**Error: "npm: command not found"**
- Node.js/npm not installed
- Install from https://nodejs.org/

---

## CORS Errors in Browser

Check browser console (F12) for errors like:
```
Access to XMLHttpRequest blocked by CORS policy
```

Solution:
- Ensure backend is running (`http://localhost:8000`)
- Check `main.py` has CORS middleware enabled
- Hard refresh browser (Ctrl+Shift+R)

---

## Image upload fails

**Error: "Failed to save image file"**
- Ensure `uploads/` folder exists
- Backend should create it at startup
- Check folder permissions

**Error: "No such file or directory"**
- Backend must create uploads folder
- Restart backend server

---

## Login/Register not working

**Error: "No such column: users.is_active"**
- Database schema outdated
- Run: `python.exe create_db.py` to recreate tables
- This will delete existing users (development only)

---

# 📱 USING THE APPLICATION

## Citizen Flow (Regular User)

1. Open http://localhost:5173
2. Click "Report a Pothole"
3. Allow location access
4. Upload image
5. Add description
6. Click "Submit Report"
7. ✅ Report submitted (visible to officials)

## Official Flow (Administrator)

1. Open http://localhost:8000/docs
2. Register as official (role: "official")
3. Login to get JWT token
4. Authorize with token (click Authorize button)
5. Call **GET /api/reports** to view all reports
6. Call **PATCH /api/reports/{id}** to update status
7. Call **DELETE /api/reports/{id}** to remove report

---

# 📊 API ENDPOINTS REFERENCE

| Endpoint | Method | Auth | Purpose |
|----------|--------|------|---------|
| `/health` | GET | No | Health check |
| `/api/register` | POST | No | Create user account |
| `/api/login` | POST | No | Get JWT token |
| `/api/report` | POST | No | Submit pothole report |
| `/api/reports` | GET | Yes* | View all reports |
| `/api/reports/{id}` | PATCH | Yes* | Update report status |
| `/api/reports/{id}` | DELETE | Yes* | Delete report |

*Yes = Requires official role

---

# 🎯 NEXT STEPS

After successful local testing:

1. **Test with Multiple Users** - Register different citizen/official accounts
2. **Test Image Upload** - Try various image formats (JPEG, PNG, etc.)
3. **Test API Limits** - Check pagination (`skip`, `limit` parameters)
4. **Test Error Cases** - Invalid coordinates, missing images, etc.
5. **Performance Testing** - Submit multiple reports simultaneously
6. **ML Integration** - When ready, integrate pothole detection model

---

# 📞 QUICK REFERENCE

## Backend (Terminal 1)
```powershell
cd "p:\Pothole detection\pothole\backend"
python.exe create_db.py  # Initialize database
python.exe -m uvicorn main:app --reload --port 8000  # Start server
# Access: http://localhost:8000/docs
```

## Frontend (Terminal 2)
```powershell
cd "p:\Pothole detection\pothole\frontend"
npm install  # Install dependencies
npm run dev  # Start dev server
# Access: http://localhost:5173
```

---

**You're all set! Happy testing! 🚀**
