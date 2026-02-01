// Report Page JavaScript

const API_BASE = 'http://localhost:8000';

// Check if backend is running
fetch(`${API_BASE}/health`)
    .then(response => {
        if (response.status === 200) {
            console.log('Backend connected');
        }
    })
    .catch(() => {
        console.warn('Backend not available at ' + API_BASE);
    });

// Location message container (for inline messages)
function showLocationMessage(message, type) {
    let msgContainer = document.getElementById('locationMessage');
    if (!msgContainer) {
        msgContainer = document.createElement('div');
        msgContainer.id = 'locationMessage';
        msgContainer.style.marginTop = '10px';
        msgContainer.style.marginBottom = '15px';
        document.getElementById('getLocationBtn').parentElement.insertBefore(msgContainer, document.getElementById('getLocationBtn').nextSibling);
    }
    
    msgContainer.className = `message message-${type}`;
    msgContainer.textContent = message;
    msgContainer.style.display = 'block';
}

// Get user's current location
document.getElementById('getLocationBtn').addEventListener('click', function() {
    if (navigator.geolocation) {
        this.textContent = 'Getting location...';
        this.disabled = true;
        
        navigator.geolocation.getCurrentPosition(
            (position) => {
                // Store location in hidden fields
                document.getElementById('latitude').value = position.coords.latitude.toFixed(4);
                document.getElementById('longitude').value = position.coords.longitude.toFixed(4);
                
                // Show inline success message
                showLocationMessage('Location detected successfully!', 'success');
                
                // Update button to show location is set
                this.textContent = 'Location Found!';
                this.style.background = 'var(--success-color)';
                
                // Reset button after 3 seconds
                setTimeout(() => {
                    this.textContent = 'Use My Current Location';
                    this.style.background = '';
                    this.disabled = false;
                }, 3000);
            },
            (error) => {
                // Show inline error message instead of alert
                let errorText = 'Unable to access your location. ';
                if (error.code === error.PERMISSION_DENIED) {
                    errorText += 'Please enable location permission in your browser settings.';
                } else if (error.code === error.POSITION_UNAVAILABLE) {
                    errorText += 'Location information is unavailable.';
                } else if (error.code === error.TIMEOUT) {
                    errorText += 'Location request timed out. Please try again.';
                } else {
                    errorText += 'Please try again.';
                }
                
                showLocationMessage(errorText, 'error');
                this.textContent = 'Use My Current Location';
                this.disabled = false;
            }
        );
    } else {
        showLocationMessage('Your browser does not support location detection. Please check your browser settings.', 'error');
    }
});

// Manual location link (non-functional for now, just prevent default)
document.getElementById('manualLocationLink').addEventListener('click', function(e) {
    e.preventDefault();
    // Placeholder for future manual location selection
    showLocationMessage('Manual location selection coming soon.', 'info');
});

// Image preview
const imageInput = document.getElementById('image');
const imagePreview = document.getElementById('imagePreview');
const previewImage = document.getElementById('previewImage');
const removeImageBtn = document.getElementById('removeImageBtn');

imageInput.addEventListener('change', function(e) {
    const file = e.target.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = function(event) {
            previewImage.src = event.target.result;
            imagePreview.style.display = 'block';
        };
        reader.readAsDataURL(file);
    }
});

removeImageBtn.addEventListener('click', function(e) {
    e.preventDefault();
    imageInput.value = '';
    imagePreview.style.display = 'none';
});

// Drag and drop for image
const fileLabel = document.querySelector('.file-label');

fileLabel.addEventListener('dragover', (e) => {
    e.preventDefault();
    fileLabel.style.background = '#e8f4fd';
});

fileLabel.addEventListener('dragleave', () => {
    fileLabel.style.background = '#f0f8ff';
});

fileLabel.addEventListener('drop', (e) => {
    e.preventDefault();
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        imageInput.files = files;
        const event = new Event('change', { bubbles: true });
        imageInput.dispatchEvent(event);
    }
});

// Form submission
document.getElementById('reportForm').addEventListener('submit', async function(e) {
    e.preventDefault();

    const latitude = document.getElementById('latitude').value;
    const longitude = document.getElementById('longitude').value;
    const description = document.getElementById('description').value;
    const imageFile = document.getElementById('image').files[0];

    const successMsg = document.getElementById('successMessage');
    const errorMsg = document.getElementById('errorMessage');

    // Hide messages
    successMsg.style.display = 'none';
    errorMsg.style.display = 'none';

    // Validate image is present (REQUIRED)
    if (!imageFile) {
        errorMsg.textContent = 'Please upload a photo of the pothole.';
        errorMsg.style.display = 'block';
        window.scrollTo({ top: 0, behavior: 'smooth' });
        return;
    }

    // Validate location is available (auto-filled)
    if (!latitude || !longitude) {
        errorMsg.textContent = 'Please click "Use My Current Location" to detect your location.';
        errorMsg.style.display = 'block';
        window.scrollTo({ top: 0, behavior: 'smooth' });
        return;
    }

    try {
        // Create FormData for multipart request
        const formData = new FormData();
        formData.append('latitude', parseFloat(latitude));
        formData.append('longitude', parseFloat(longitude));
        formData.append('description', description);
        formData.append('image', imageFile);

        const submitBtn = document.getElementById('submitBtn');
        submitBtn.disabled = true;
        submitBtn.textContent = 'Submitting...';

        const response = await fetch(`${API_BASE}/report`, {
            method: 'POST',
            body: formData
        });

        if (response.ok) {
            const data = await response.json();
            successMsg.style.display = 'block';
            
            // Reset form
            document.getElementById('reportForm').reset();
            document.getElementById('imagePreview').style.display = 'none';
            
            // Hide location message if present
            const locationMsg = document.getElementById('locationMessage');
            if (locationMsg) {
                locationMsg.style.display = 'none';
            }
            
            console.log('Report submitted:', data);
            
            // Redirect after 2 seconds
            setTimeout(() => {
                window.location.href = 'index.html';
            }, 2000);
        } else {
            const error = await response.json();
            errorMsg.textContent = `${error.detail || 'Unable to submit report. Please try again.'}`;
            errorMsg.style.display = 'block';
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }
    } catch (error) {
        console.error('Error:', error);
        errorMsg.textContent = 'Connection error. Please check that the server is running and try again.';
        errorMsg.style.display = 'block';
        window.scrollTo({ top: 0, behavior: 'smooth' });
    } finally {
        const submitBtn = document.getElementById('submitBtn');
        submitBtn.disabled = false;
        submitBtn.textContent = 'Submit Report';
    }
});
