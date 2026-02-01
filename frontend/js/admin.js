// Admin Dashboard JavaScript

const API_BASE = 'http://localhost:8000';
let allReports = [];
let map;

// Check authentication
function checkAuth() {
    const token = localStorage.getItem('access_token') || localStorage.getItem('token');
    const username = localStorage.getItem('username');

    if (!token) {
        window.location.href = 'admin-login.html';
        return;
    }

    // Show user greeting
    if (username) {
        document.getElementById('userGreeting').textContent = `Welcome, ${username}!`;
    }
}

// Logout
document.getElementById('logout-btn').addEventListener('click', function(e) {
    e.preventDefault();
    localStorage.removeItem('access_token');
    localStorage.removeItem('username');
    localStorage.removeItem('token');
    window.location.href = 'index.html';
});

// Initialize map
function initMap() {
    map = L.map('map').setView([12.9716, 77.5946], 13); // Bangalore center

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19
    }).addTo(map);
}

// Load reports
async function loadReports() {
    try {
        const token = localStorage.getItem('access_token') || localStorage.getItem('token');
        
        const response = await fetch(`${API_BASE}/reports`, {
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });

        if (!response.ok) {
            if (response.status === 401) {
                window.location.href = 'admin-login.html';
            }
            throw new Error('Failed to load reports');
        }

        allReports = await response.json();
        displayReports(allReports);
        displayStats();
        addMarkersToMap(allReports);
    } catch (error) {
        console.error('Error loading reports:', error);
        document.getElementById('reportsBody').innerHTML = `
            <tr>
                <td colspan="7" style="text-align: center; padding: 20px; color: red;">
                    Error loading reports. Please refresh the page.
                </td>
            </tr>
        `;
    }
}

// Display stats
function displayStats() {
    const total = allReports.length;
    const pending = allReports.filter(r => r.status === 'Pending').length;
    const inProgress = allReports.filter(r => r.status === 'In Progress').length;
    const resolved = allReports.filter(r => r.status === 'Resolved').length;

    document.getElementById('statTotal').textContent = total;
    document.getElementById('statPending').textContent = pending;
    document.getElementById('statInProgress').textContent = inProgress;
    document.getElementById('statResolved').textContent = resolved;
}

// Display reports in table
function displayReports(reports) {
    const tbody = document.getElementById('reportsBody');

    if (reports.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" style="text-align: center; padding: 20px;">
                    No reports found
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = reports.map(report => `
        <tr>
            <td>${report.id}</td>
            <td>${report.area || 'Unknown'}</td>
            <td>
                <span class="status-badge" style="background: ${getSeverityColor(report.severity)};">
                    ${report.severity || 'N/A'}
                </span>
            </td>
            <td>
                <span class="status-badge status-${report.status.toLowerCase().replace(' ', '-')}">
                    ${report.status || 'Pending'}
                </span>
            </td>
            <td>${report.confidence ? (report.confidence * 100).toFixed(1) + '%' : 'N/A'}</td>
            <td>${formatDate(report.created_at)}</td>
            <td>
                <button class="btn btn-primary" onclick="viewDetails(${report.id})">View</button>
            </td>
        </tr>
    `).join('');
}

// Get severity color
function getSeverityColor(severity) {
    const colors = {
        'low': '#d4edda',
        'medium': '#fff3cd',
        'high': '#f8d7da',
        'critical': '#f5c6cb'
    };
    return colors[severity?.toLowerCase()] || '#e2e3e5';
}

// Add markers to map
function addMarkersToMap(reports) {
    reports.forEach(report => {
        if (report.latitude && report.longitude) {
            const marker = L.marker([report.latitude, report.longitude]).addTo(map);
            marker.bindPopup(`
                <strong>${report.area || 'Unnamed Location'}</strong><br>
                Severity: ${report.severity || 'N/A'}<br>
                Status: ${report.status}<br>
                <button onclick="viewDetails(${report.id})" class="btn btn-primary" style="margin-top: 5px; font-size: 12px;">View Details</button>
            `);

            // Color marker based on severity
            const severityColors = {
                'low': 'green',
                'medium': 'orange',
                'high': 'red',
                'critical': 'darkred'
            };
            const color = severityColors[report.severity?.toLowerCase()] || 'blue';
            
            // Change marker color using custom icons
            marker.setIcon(L.icon({
                iconUrl: `https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-${color}.png`,
                shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/0.7.7/images/marker-shadow.png',
                iconSize: [25, 41],
                iconAnchor: [12, 41],
                popupAnchor: [1, -34],
                shadowSize: [41, 41]
            }));
        }
    });
}

// View report details
function viewDetails(reportId) {
    const report = allReports.find(r => r.id === reportId);
    if (!report) return;

    const modal = document.getElementById('reportDetailModal');
    const details = document.getElementById('reportDetails');

    // Store report ID in modal for status update
    modal.dataset.reportId = reportId;

    details.innerHTML = `
        <p><strong>ID:</strong> ${report.id}</p>
        <p><strong>Area:</strong> ${report.area || 'Unknown'}</p>
        <p><strong>Location:</strong> ${report.latitude}, ${report.longitude}</p>
        <p><strong>Description:</strong> ${report.description || 'No description'}</p>
        <p><strong>Severity:</strong> <span style="color: ${getSeverityColor(report.severity)}; font-weight: bold;">${report.severity || 'N/A'}</span></p>
        <p><strong>Confidence:</strong> ${report.confidence ? (report.confidence * 100).toFixed(1) + '%' : 'N/A'}</p>
        <p><strong>Detections:</strong> ${report.detections_count || '0'}</p>
        <p><strong>Status:</strong> ${report.status}</p>
        <p><strong>Date:</strong> ${formatDate(report.created_at)}</p>
        ${report.image_path ? `<p><strong>Image:</strong><br><img src="${API_BASE}${report.image_path}" style="max-width: 100%; height: auto; border-radius: 5px; margin-top: 10px;"></p>` : ''}
    `;

    modal.style.display = 'block';
}

// Format date
function formatDate(dateString) {
    if (!dateString) return 'N/A';
    try {
        return new Date(dateString).toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    } catch {
        return dateString;
    }
}

// Filter reports
document.getElementById('searchInput').addEventListener('input', filterReports);
document.getElementById('statusFilter').addEventListener('change', filterReports);
document.getElementById('severityFilter').addEventListener('change', filterReports);

function filterReports() {
    const search = document.getElementById('searchInput').value.toLowerCase();
    const status = document.getElementById('statusFilter').value;
    const severity = document.getElementById('severityFilter').value;

    const filtered = allReports.filter(r => {
        const matchSearch = !search || (r.area || '').toLowerCase().includes(search);
        const matchStatus = !status || r.status === status;
        const matchSeverity = !severity || r.severity === severity;
        return matchSearch && matchStatus && matchSeverity;
    });

    displayReports(filtered);
}

// Modal close
document.getElementById('closeModal').addEventListener('click', function() {
    document.getElementById('reportDetailModal').style.display = 'none';
});

document.getElementById('closeDetailBtn').addEventListener('click', function() {
    document.getElementById('reportDetailModal').style.display = 'none';
});

// Update status
document.getElementById('updateStatusBtn').addEventListener('click', async function() {
    const newStatus = document.getElementById('statusUpdate').value;
    const reportId = document.getElementById('reportDetailModal').dataset.reportId;
    
    if (!newStatus) {
        alert('Please select a status');
        return;
    }

    try {
        const token = localStorage.getItem('access_token') || localStorage.getItem('token');
        const formData = new FormData();
        formData.append('new_status', newStatus);

        const response = await fetch(`${API_BASE}/reports/${reportId}`, {
            method: 'PATCH',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData
        });

        if (response.ok) {
            alert(`Status updated to "${newStatus}" successfully`);
            document.getElementById('reportDetailModal').style.display = 'none';
            loadReports(); // Refresh reports
        } else {
            alert('Failed to update status. Please try again.');
        }
    } catch (error) {
        console.error('Error updating status:', error);
        alert('Error updating status');
    }
});

// Initialize
window.addEventListener('load', function() {
    checkAuth();
    initMap();
    loadReports();
    
    // Refresh reports every 30 seconds
    setInterval(loadReports, 30000);
});
