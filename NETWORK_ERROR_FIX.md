# Network Error Troubleshooting Checklist

## ✅ ISSUE FOUND & FIXED

**Root Cause**: App.jsx was checking for the OLD token key `'token'` instead of the NEW key `'access_token'`

This caused:
- Login to appear to fail (isLoggedIn stayed false)
- Requests to fail because component didn't redirect properly
- Network errors because routes weren't loading

**Fixed**: Updated App.jsx line 9 to use `'access_token'`

---

## 🔍 DIAGNOSTIC STEPS

### 1. Verify Backend is Running

```powershell
# In Terminal 1
cd "p:\Pothole detection\pothole\backend"
python.exe -m uvicorn main:app --reload --port 8000
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

### 2. Test Backend Health Endpoint

Open a NEW terminal and run:

```powershell
# Test backend responds
Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing
```

Expected: Status 200 with `{"status":"ok"}`

### 3. Clear Frontend Cache & Restart

```powershell
# In Terminal 2 (Frontend)
cd "p:\Pothole detection\pothole\frontend"

# Kill the dev server
Ctrl + C

# Clear cache
Remove-Item -Path node_modules\.vite -Recurse -Force

# Restart dev server
npm run dev
```

### 4. Check Browser DevTools

1. Open http://localhost:5173 in browser
2. Press **F12** to open DevTools
3. Go to **Console** tab
4. Go to **Network** tab
5. Try submitting a form
6. Look for:
   - ✅ Request to `http://localhost:8000/report` (should show)
   - ❌ CORS errors (should NOT show)
   - ❌ "Network Error" (should NOT show)

### 5. Check localStorage in DevTools

1. Press **F12** in browser
2. Go to **Application** tab
3. Click **Local Storage**
4. After login, you should see:
   - Key: `access_token`
   - Value: (long JWT string)

If you see `token` instead, the old code is still running.

### 6. Verify All Files Were Updated

```powershell
# Search for any remaining hardcoded URLs
Select-String -Path "p:\Pothole detection\pothole\frontend\src\**\*.jsx" -Pattern "http://localhost" -Recurse
```

Should return NO matches.

---

## 📋 ALL UPDATED FILES

These files have been updated to use centralized axiosInstance:

✅ `src/api/axiosInstance.js` - Centralized configuration
✅ `src/components/PotholeForm.jsx` - Uses `/report` endpoint
✅ `src/components/Dashboard.jsx` - Uses `/reports` endpoint
✅ `src/pages/OfficialLogin.jsx` - Uses `/login` endpoint
✅ `src/App.jsx` - Now checks `access_token` (JUST FIXED)

---

## 🚨 IF STILL GETTING NETWORK ERROR

### Scenario 1: Backend not running
```
Error: Network Error
Reason: Backend on port 8000 not responding
Solution: Start backend in Terminal 1 with uvicorn
```

### Scenario 2: Frontend still using old token key
```
Error: Logged in but requests fail
Reason: App.jsx checking wrong localStorage key
Solution: FIXED - App.jsx now checks 'access_token'
```

### Scenario 3: CORS errors
```
Error: 'Access to XMLHttpRequest blocked by CORS policy'
Reason: Backend CORS not configured
Solution: Backend main.py already has CORS enabled with allow_origins=["*"]
```

### Scenario 4: Port conflict
```
Error: Connection refused on port 8000
Reason: Another process using port 8000
Solution: 
  Get-NetTCPConnection -LocalPort 8000 | Select-Object -ExpandProperty OwningProcess
  Kill-Process -Id <PID> -Force
```

---

## ✅ VERIFICATION STEPS (DO THIS NOW)

1. **Terminal 1**: Verify backend running
   ```powershell
   # You should see "Application startup complete."
   ```

2. **Terminal 2**: Hard refresh frontend (Ctrl+Shift+R)

3. **Browser F12 Console**: Should have NO errors

4. **Try Login**:
   - Register: Username `test1`, Password `pass123`
   - Then login with same credentials
   - Should redirect to dashboard
   - Check localStorage has `access_token` key

5. **Submit Report**:
   - Go back to home (/)
   - Upload image
   - Should NOT get network error
   - Should see "✅ Thank you! Report submitted."

---

## 🎯 NEXT: Run These Commands

### Terminal 1 (Backend):
```powershell
cd "p:\Pothole detection\pothole\backend"
python.exe -m uvicorn main:app --reload --port 8000
```

### Terminal 2 (Frontend):
```powershell
cd "p:\Pothole detection\pothole\frontend"
npm run dev
```

Then open http://localhost:5173 and test!

