// Admin Login Page JavaScript

const API_BASE = 'http://localhost:8000';

// ===== AUTHENTICATION FUNCTIONS =====

// Check if already logged in - run IMMEDIATELY
function checkExistingAuth() {
    const token = localStorage.getItem('token');
    if (token) {
        console.log('Token found, redirecting to dashboard...');
        window.location.href = 'dashboard.html';
        return true;
    }
    return false;
}

// Update navbar based on login status
function updateNavbar() {
    const token = localStorage.getItem('token');
    const navReport = document.getElementById('nav-report');
    const navLogin = document.getElementById('nav-login');
    const navDashboard = document.getElementById('nav-dashboard');
    const navLogout = document.getElementById('nav-logout');
    
    if (token) {
        navReport.style.display = 'none';
        navLogin.style.display = 'none';
        navDashboard.style.display = 'block';
        navLogout.style.display = 'block';
    } else {
        navReport.style.display = 'block';
        navLogin.style.display = 'block';
        navDashboard.style.display = 'none';
        navLogout.style.display = 'none';
    }
}

// Handle logout
if (document.getElementById('logout-btn')) {
    document.getElementById('logout-btn').addEventListener('click', function(e) {
        e.preventDefault();
        localStorage.removeItem('token');
        localStorage.removeItem('username');
        localStorage.removeItem('access_token');
        window.location.href = 'index.html';
    });
}

// Toggle between login and registration
document.getElementById('registerToggle').addEventListener('click', function() {
    document.querySelector('.login-box').style.display = 'none';
    document.getElementById('registerBox').style.display = 'block';
});

document.getElementById('backToLogin').addEventListener('click', function(e) {
    e.preventDefault();
    document.querySelector('.login-box').style.display = 'block';
    document.getElementById('registerBox').style.display = 'none';
    document.getElementById('registerForm').reset();
    document.getElementById('registerErrorMessage').style.display = 'none';
    document.getElementById('registerSuccessMessage').style.display = 'none';
});

// Login form submission
document.getElementById('loginForm').addEventListener('submit', async function(e) {
    e.preventDefault();

    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const errorMsg = document.getElementById('errorMessage');

    errorMsg.style.display = 'none';

    try {
        const formData = new FormData();
        formData.append('username', username);
        formData.append('password', password);

        const loginBtn = document.getElementById('loginBtn');
        loginBtn.disabled = true;
        loginBtn.textContent = 'Logging in...';

        const response = await fetch(`${API_BASE}/login`, {
            method: 'POST',
            body: formData
        });

        if (response.ok) {
            const data = await response.json();
            
            // IMPORTANT: Save token to localStorage with key "token"
            const accessToken = data.access_token;
            localStorage.setItem('token', accessToken);
            localStorage.setItem('access_token', accessToken);
            localStorage.setItem('username', username);
            
            console.log('Login successful! Token saved.');
            console.log('Token:', accessToken.substring(0, 20) + '...');
            
            // Update navbar immediately
            updateNavbar();
            
            // Wait a moment to ensure storage is synced, then redirect
            setTimeout(() => {
                console.log('Redirecting to dashboard...');
                window.location.href = 'dashboard.html';
            }, 100);
        } else {
            const errorData = await response.json().catch(() => ({}));
            errorMsg.textContent = 'Invalid username or password. Please try again.';
            errorMsg.style.display = 'block';
            console.error('Login failed:', errorData);
        }
    } catch (error) {
        console.error('Error:', error);
        errorMsg.textContent = 'Connection error. Please try again.';
        errorMsg.style.display = 'block';
    } finally {
        const loginBtn = document.getElementById('loginBtn');
        loginBtn.disabled = false;
        loginBtn.textContent = 'Login';
    }
});

// Registration form submission
document.getElementById('registerForm').addEventListener('submit', async function(e) {
    e.preventDefault();

    const username = document.getElementById('regUsername').value;
    const password = document.getElementById('regPassword').value;
    const role = document.getElementById('regRole').value;
    
    const errorMsg = document.getElementById('registerErrorMessage');
    const successMsg = document.getElementById('registerSuccessMessage');

    errorMsg.style.display = 'none';
    successMsg.style.display = 'none';

    if (password.length < 6) {
        errorMsg.textContent = 'Password must be at least 6 characters';
        errorMsg.style.display = 'block';
        return;
    }

    try {
        const formData = new FormData();
        formData.append('username', username);
        formData.append('password', password);
        formData.append('role', role);

        const registerBtn = document.getElementById('registerBtn');
        registerBtn.disabled = true;
        registerBtn.textContent = 'Creating Account...';

        const response = await fetch(`${API_BASE}/register`, {
            method: 'POST',
            body: formData
        });

        if (response.ok) {
            successMsg.textContent = 'Account created successfully! Please log in.';
            successMsg.style.display = 'block';
            
            // Clear form and switch to login after 2 seconds
            setTimeout(() => {
                document.getElementById('regUsername').value = '';
                document.getElementById('regPassword').value = '';
                document.getElementById('regRole').value = 'official';
                document.getElementById('username').value = username;
                document.getElementById('password').value = '';
                document.querySelector('.login-box').style.display = 'block';
                document.getElementById('registerBox').style.display = 'none';
                successMsg.style.display = 'none';
                document.getElementById('registerSuccessMessage').style.display = 'none';
            }, 2000);
        } else {
            const error = await response.json();
            errorMsg.textContent = `${error.detail || 'Username already exists'}`;
            errorMsg.style.display = 'block';
        }
    } catch (error) {
        console.error('Error:', error);
        errorMsg.textContent = 'Connection error. Please try again.';
        errorMsg.style.display = 'block';
    } finally {
        const registerBtn = document.getElementById('registerBtn');
        registerBtn.disabled = false;
        registerBtn.textContent = 'Create Account';
    }
});

// ===== PAGE INITIALIZATION =====

// Handle logout button
function setupLogoutHandler() {
    const logoutBtn = document.getElementById('logout-btn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', function(e) {
            e.preventDefault();
            console.log('Logging out...');
            localStorage.removeItem('token');
            localStorage.removeItem('access_token');
            localStorage.removeItem('username');
            window.location.href = 'index.html';
        });
    }
}

// Initialize on page load - check auth FIRST
document.addEventListener('DOMContentLoaded', function() {
    console.log('admin-login.js: Page loaded');
    
    // Check if already logged in FIRST (before form listeners)
    if (checkExistingAuth()) {
        console.log('Already logged in, redirecting...');
        return; // Exit early
    }
    
    // User is not logged in, set up the page
    updateNavbar();
    setupLogoutHandler();
    console.log('admin-login.js: Page initialized');
});
