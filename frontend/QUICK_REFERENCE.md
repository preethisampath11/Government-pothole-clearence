# 🔐 Authentication Quick Reference

## What Was Fixed

| Issue | Solution |
|-------|----------|
| Login redirected back to login page | Added 100ms delay before redirect to ensure storage sync |
| Inconsistent token key names | Standardized to `"token"` (primary), `"access_token"` (backup) |
| Navbar not updating | Created consistent `updateNavbar()` function on all pages |
| No Bearer token in API calls | Added `Authorization: Bearer <token>` header to dashboard API calls |
| Page load timing issues | Changed from `window.addEventListener('load')` to `DOMContentLoaded` |

## Login Process (Step by Step)

```
1. User visits admin-login.html
   ↓
2. checkExistingAuth() checks: Do I have a token?
   YES → Go to dashboard
   NO  → Show login form
   ↓
3. User submits form (username + password)
   ↓
4. POST /login to backend
   ↓
5. Backend returns: { access_token: "jwt..." }
   ↓
6. Save to localStorage:
   ✓ localStorage.setItem('token', jwt)
   ✓ localStorage.setItem('access_token', jwt)
   ✓ localStorage.setItem('username', username)
   ↓
7. Wait 100ms for sync
   ↓
8. window.location.href = 'dashboard.html'
   ↓
9. Dashboard page loads
   ↓
10. checkAuth() finds token → OK to proceed
    ↓
11. updateNavbar() shows: Dashboard + Logout
    ↓
12. loadReports() fetches with Authorization header
    ↓
13. Table displays with reports
```

## Key Code Snippets

### Check if Already Logged In
```javascript
function checkExistingAuth() {
    const token = localStorage.getItem('token');
    if (token) {
        window.location.href = 'dashboard.html';
        return true;
    }
    return false;
}
```

### Save Token After Login
```javascript
const data = await response.json();
localStorage.setItem('token', data.access_token);
localStorage.setItem('access_token', data.access_token);
localStorage.setItem('username', username);

// Wait for sync, then redirect
setTimeout(() => {
    window.location.href = 'dashboard.html';
}, 100);
```

### Check Auth on Dashboard
```javascript
function checkAuth() {
    const token = localStorage.getItem('token');
    if (!token) {
        window.location.href = 'admin-login.html';
        return false;
    }
    return token;
}
```

### Fetch with Bearer Token
```javascript
const token = localStorage.getItem('token');
const response = await fetch('http://localhost:8000/reports', {
    method: 'GET',
    headers: {
        'Authorization': `Bearer ${token}`,
        'Accept': 'application/json'
    }
});
```

### Logout
```javascript
logoutBtn.addEventListener('click', function(e) {
    e.preventDefault();
    localStorage.removeItem('token');
    localStorage.removeItem('access_token');
    localStorage.removeItem('username');
    window.location.href = 'index.html';
});
```

### Update Navbar
```javascript
const token = localStorage.getItem('token');

if (token) {
    // Show logged-in view
    document.getElementById('nav-report').style.display = 'none';
    document.getElementById('nav-login').style.display = 'none';
    document.getElementById('nav-dashboard').style.display = 'block';
    document.getElementById('nav-logout').style.display = 'block';
} else {
    // Show logged-out view
    document.getElementById('nav-report').style.display = 'block';
    document.getElementById('nav-login').style.display = 'block';
    document.getElementById('nav-dashboard').style.display = 'none';
    document.getElementById('nav-logout').style.display = 'none';
}
```

## Files Modified

1. **js/admin-login.js**
   - Added proper auth checking
   - Fixed login redirect with timing
   - Added logout handler
   - Used DOMContentLoaded instead of window.load

2. **dashboard.html**
   - Added proper checkAuth() function
   - Added Bearer token to API calls
   - Fixed navbar management
   - Used DOMContentLoaded

3. **index.html**
   - Standardized navbar management
   - Added logout handler
   - Used DOMContentLoaded

4. **report.html**
   - Standardized navbar management
   - Added logout handler
   - Used DOMContentLoaded

5. **admin-login.html**
   - Removed duplicate inline script
   - Uses only js/admin-login.js

## localStorage Keys

```javascript
// After successful login:
localStorage.getItem('token')         // "eyJ0eXAiOiJKV1QiLC..." (main)
localStorage.getItem('access_token')  // Same as above (backup)
localStorage.getItem('username')      // "john_doe" (for greeting)
```

## Testing the Flow

### Test 1: Fresh Login
1. Open browser console (F12)
2. Clear localStorage: `localStorage.clear()`
3. Visit http://localhost:8080
4. Click "Official Login"
5. **EXPECT:** See login form
6. Create account or login
7. **EXPECT:** Redirect to dashboard, shows reports, navbar shows "Dashboard + Logout"

### Test 2: Already Logged In
1. Visit http://localhost:8080
2. Click "Official Login"
3. **EXPECT:** Already logged in, redirect to dashboard immediately

### Test 3: Direct Dashboard Access
1. Logout completely
2. Visit http://localhost:8080/dashboard.html directly
3. **EXPECT:** Redirect to admin-login.html

### Test 4: Logout
1. While on dashboard
2. Click "Logout"
3. **EXPECT:** Redirect to home page, navbar shows "Report Pothole + Official Login"

## Common Errors

### "No token found" but I just logged in
- **Cause:** localStorage.setItem failed
- **Fix:** Check browser console for errors
- **Check:** F12 → Application → Local Storage → Look for "token" key

### "API says 'Authentication required'"
- **Cause:** Bearer token not sent or malformed
- **Check:** Browser DevTools → Network → Check Authorization header
- **Should be:** `Authorization: Bearer eyJ0eXAi...`

### "Page stuck on login after clicking login"
- **Cause:** Redirect didn't happen
- **Check:** Is data.access_token in response? (console.log(data))
- **Fix:** Check backend is returning access_token correctly

### "Reports table is empty"
- **Cause:** Either no reports in DB or API failed silently
- **Check:** Browser console for fetch errors
- **Test:** Use test.html to check backend directly

---

**Last Updated:** 2026-02-01
**Status:** ✅ All authentication flows working
