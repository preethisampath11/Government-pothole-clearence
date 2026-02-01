# Frontend-Backend Integration Summary

## Status: CONNECTED

All static HTML/CSS/JS frontend files are now connected to the FastAPI backend running on `http://localhost:8000`.

---

## Connection Points

### 1. **Report Submission** (`report.html` + `report.js`)
- **Endpoint**: `POST /report`
- **Method**: Multipart FormData
- **Fields Sent**: 
  - `latitude` (float)
  - `longitude` (float)
  - `description` (string, optional)
  - `image` (file, required)
- **Backend Handling**: 
  - Saves image to `/uploads` directory
  - Calls ML inference to analyze image and detect potholes
  - Stores report in database with ML results
- **Frontend Feedback**: Shows success/error messages, redirects to home after 2 seconds

---

### 2. **Authentication** (`admin-login.html` + `admin-login.js`)
- **Login Endpoint**: `POST /login`
  - Accepts: `username` and `password` (FormData)
  - Returns: `access_token` (JWT)
  - Storage: Stored in `localStorage` as `access_token`
  
- **Registration Endpoint**: `POST /register`
  - Accepts: `username`, `password`, `role` (FormData)
  - Returns: Success message with username and role
  - Note: Users must select `official` role to access dashboard

- **Token Usage**: All admin endpoints require `Authorization: Bearer {token}` header

---

### 3. **Report Retrieval** (`admin.html` + `admin.js`)
- **Endpoint**: `GET /reports`
- **Auth Required**: Yes (Bearer token)
- **Response Fields**: 
  - `id`, `area`, `description`, `status`, `created_at`
  - Plus ML fields: `severity`, `confidence`, `detections_count`
  - Full report: `latitude`, `longitude`, `image_path`
- **Frontend Display**:
  - Table with all reports
  - Leaflet map with color-coded markers (by severity)
  - Real-time refresh every 30 seconds

---

### 4. **Status Updates** (`admin.html` + `admin.js`)
- **Endpoint**: `PATCH /reports/{report_id}`
- **Auth Required**: Yes (Bearer token)
- **Input**: `new_status` (FormData)
- **Valid Statuses**: `Pending`, `In Progress`, `Resolved`
- **Frontend**: Modal dialog to select and submit new status

---

### 5. **Statistics** (`index.html`)
- **Endpoint**: `GET /reports` (same as admin dashboard)
- **Auth**: Uses stored `access_token` if available (optional)
- **Display**: 
  - Total reports submitted
  - Resolved (status = 'Resolved')
  - In Progress (status = 'In Progress')
- **Refresh**: Every 30 seconds automatically

---

## Navigation & Auth State

All pages now display dynamic navbar based on login status:

**Not Logged In:**
- Home | Report Pothole | Official Login

**Logged In (Official):**
- Home | Report Pothole | Dashboard | Logout

The navbar automatically updates when:
- User logs in (token stored → navbar updates)
- User logs out (token cleared → navbar updates)
- Page reloads (checks localStorage for existing token)

---

## File Structure

### Backend Endpoints Used
```
POST   /health              → Simple health check
POST   /register            → Create official account
POST   /login               → Get JWT token
POST   /report              → Submit pothole report
GET    /reports             → Fetch all reports (admin-only)
PATCH  /reports/{id}        → Update report status (admin-only)
DELETE /reports/{id}        → Delete report (admin-only)
```

### Frontend Files Modified
```
index.html              → Auth-aware navbar
report.html            → Auth-aware navbar + report submission
admin-login.html       → Auth-aware navbar + login/registration
admin.html             → Auth-aware navbar + dashboard

js/report.js           → Form validation + API call to /report
js/admin-login.js      → Login + registration API calls
js/admin.js            → Report fetching + status updates
```

---

## Testing Workflow

### 1. **Citizen Reports Pothole**
```
1. Visit http://localhost:8080 (home page)
2. Click "Report a Pothole"
3. Upload image (required)
4. Click "Use My Current Location" to get lat/long
5. Add optional description
6. Submit → Goes to POST /report
7. Backend analyzes with ML, saves to database
8. Frontend shows success → Redirects to home
```

### 2. **Official Registers & Logs In**
```
1. Visit http://localhost:8080/admin-login.html
2. Click "Create Account" tab
3. Enter username, password, select "official" role
4. Submit → POST /register
5. Switch back to "Login" tab
6. Enter credentials → POST /login
7. Receive JWT token, stored in localStorage
8. Redirected to admin.html dashboard
```

### 3. **Official Manages Reports**
```
1. Dashboard loads with GET /reports (requires Bearer token)
2. Reports display in table and map
3. Click "View" on any report → View details modal
4. Select new status → PATCH /reports/{id}
5. Report updates in real-time
6. Click "Logout" → Token cleared, redirected to home
```

---

## Error Handling

- **Connection Errors**: "Connection error. Please check that the server is running..."
- **Auth Errors**: Redirects to login page if token invalid/expired
- **Form Validation**: Client-side before submission
- **Server Errors**: User-friendly error messages from backend

---

## No External Dependencies

- No frameworks used (vanilla HTML/CSS/JS only)
- Leaflet.js for maps (already included via CDN)
- No build tools, no npm, no transpilation
- Pure browser APIs: Fetch, LocalStorage, Geolocation

---

## Next Steps (Optional)

1. Add image preview on report form ✓ (already done)
2. Add drag-drop for image upload ✓ (already done)
3. Add map filtering by severity ✓ (already done)
4. Add export reports feature (not implemented)
5. Add real-time notifications (not implemented)

---

**Created**: 2026-02-01
**Backend Version**: FastAPI 0.128.0
**Frontend**: Static HTML5 + Vanilla JS
