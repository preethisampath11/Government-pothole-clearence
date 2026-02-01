# Pothole Detection ML Service

A FastAPI-based ML inference service for pothole detection using Roboflow API. This service accepts images, processes them through a Roboflow detection model, filters by confidence, assigns severity levels based on bounding box area, and returns normalized JSON output.

## Features

- **FastAPI Framework**: Modern, fast web framework for building APIs
- **Roboflow Integration**: Seamless integration with Roboflow's pothole detection API
- **Confidence Filtering**: Filter detections by confidence threshold
- **Severity Assessment**: Automatic severity classification based on detection size:
  - **Low**: < 1% of image area
  - **Medium**: 1-5% of image area
  - **High**: 5-15% of image area
  - **Critical**: ≥ 15% of image area
- **Batch Processing**: Process multiple images in a single request
- **Normalized JSON Output**: Consistent, structured response format with strongly-typed models
- **CORS Support**: Cross-origin requests enabled
- **Logging**: Comprehensive logging for debugging and monitoring
- **Image Validation**: Format and size validation before processing
- **Demo Mode Enhancements**:
  - Automatic noise suppression for small bounding boxes
  - Default severity filtering to reduce false positives
  - Explicit reasoning for no-detection results
- **Strong Type Safety**: Pydantic models with strict validation (BoundingBox, ImageInfo, ModelInfo, Literal severity types)

## Project Structure

```
.
├── main.py                 # FastAPI application and endpoints
├── config.py              # Configuration and constants
├── models.py              # Pydantic models for request/response
├── utils.py               # Utility functions for image processing and API calls
├── test_client.py         # Example client for testing the service
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
└── README.md             # This file
```

## Installation

### 1. Clone or setup the workspace
```bash
cd "p:\Pothole detection\ML"
```

### 2. Create virtual environment (optional but recommended)
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # Linux/Mac
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
# Copy the example file
copy .env.example .env

# Edit .env and add your Roboflow credentials:
# ROBOFLOW_API_KEY=your_api_key_here
# ROBOFLOW_PROJECT_ID=your_project_id_here
```

## Roboflow Setup

1. Create an account at [Roboflow](https://roboflow.com)
2. Train or use an existing pothole detection model
3. Get your API key and project ID from your Roboflow project settings
4. Add credentials to `.env` file

## Running the Service

#### Start the server
```bash
# Windows
"P:/Pothole detection/ML/.venv/Scripts/python.exe" main.py

# Linux/Mac
python main.py
```

The service will start on `http://localhost:8000`

#### Access API documentation
- **Swagger UI**: http://localhost:8000/docs (interactive testing)
- **ReDoc**: http://localhost:8000/redoc (API reference)

#### Local testing (without server)
```bash
# Test all sample images with demo enhancements
python test_demo.py

# Or use the original test client
python test_client.py
```

## API Endpoints

### Health Check
```
GET /health
```
Returns service status

### Single Image Inference
```
POST /infer
```
**Parameters:**
- `file`: Image file (form-data, required)
- `confidence_threshold`: Confidence filter 0-1 (default: 0.5)
- `severity_filter`: Filter by severity - "low", "medium", "high", "critical" (optional)

**Response:**
```json
{
  "success": true,
  "image_info": {
    "width": 1920,
    "height": 1080,
    "area": 2073600,
    "filename": "pothole1.jpg"
  },
  "detections_count": 2,
  "detections": [
    {
      "class_name": "pothole",
      "confidence": 0.95,
      "bbox": {
        "x": 100.0,
        "y": 150.0,
        "width": 80.0,
        "height": 60.0
      },
      "bbox_area": 4800.0,
      "severity": "medium",
      "severity_score": 0.0231
    }
  ],
  "model_info": {
    "source": "roboflow-pretrained",
    "project_id": "YOUR_PROJECT_ID"
  },
  "processing_time_ms": 1234.56,
  "reason": null,
  "error": null
}
```

**Demo Mode Enhancements:**
- When no detections are found, the `reason` field explains why (e.g., "No potholes detected in image", "No detections met severity threshold 'medium'")
- Small bounding boxes (< 0.2% of image area by default) are automatically suppressed as noise
- If no severity_filter is provided, a default filter ("medium" by default) is applied in demo mode

### Batch Image Inference
```
POST /batch_infer
```
Process multiple images in one request

**Parameters:**
- `files`: Multiple image files (form-data)
- `confidence_threshold`: Confidence filter 0-1 (default: 0.5)

### Configuration
```
GET /config
```
Returns service configuration (non-sensitive)

## Testing

### Using the test client
```bash
python test_client.py
```

### Using cURL
```bash
# Single image inference
curl -X POST "http://localhost:8000/infer" \
  -F "file=@sample_images/pothole1.jfif" \
  -F "confidence_threshold=0.5"

# With severity filter
curl -X POST "http://localhost:8000/infer" \
  -F "file=@sample_images/pothole1.jfif" \
  -F "confidence_threshold=0.5" \
  -F "severity_filter=high"
```

### Using Python requests
```python
import requests

with open("sample_images/pothole1.jfif", "rb") as f:
    files = {"file": f}
    data = {
        "confidence_threshold": 0.5,
        "severity_filter": "medium"
    }
    
    response = requests.post(
        "http://localhost:8000/infer",
        files=files,
        data=data
    )
    
    print(response.json())
```

## Response Structure

### Detection Object
```json
{
  "class_name": "pothole",
  "confidence": 0.95,
  "bbox": {
    "x": 100,
    "y": 150,
    "width": 80,
    "height": 60
  },
  "bbox_area": 4800,
  "severity": "medium",
  "severity_score": 0.0231
}
```

### Severity Score
The `severity_score` is a normalized value (0-1) representing the percentage of the image covered by the pothole:
- 0.0 = 0% of image area
- 1.0 = 100% of image area

## Configuration Customization

Edit `config.py` or set environment variables in `.env` to customize:

### Severity Thresholds
```python
SEVERITY_THRESHOLDS = {
    "low": 0.01,        # < 1% of image
    "medium": 0.05,     # < 5% of image
    "high": 0.15,       # < 15% of image
    "critical": 1.0     # >= 15% of image
}
```

### Demo Mode Configuration
```python
# Default severity filter for demo mode (set to None to disable)
DEMO_DEFAULT_SEVERITY_FILTER = "medium"

# Minimum bounding box area as percentage of image area (noise suppression)
DEMO_MIN_BBOX_AREA_PERCENT = 0.002  # 0.2% of image
```

**Environment variables:**
```bash
DEMO_DEFAULT_SEVERITY_FILTER=medium
DEMO_MIN_BBOX_AREA_PERCENT=0.002
RUN_MODE=demo  # or "prod" for production
```

### Image Limits
```python
MAX_IMAGE_SIZE = 10485760  # 10MB
ALLOWED_FORMATS = {"jpeg", "jpg", "png", "bmp"}
```

### Server Settings
```python
HOST = "0.0.0.0"
PORT = 8000
DEBUG = False
ROBOFLOW_TIMEOUT = 10  # seconds
```

## Error Handling

The service handles various error cases:

- **Invalid image format**: Returns 400 error with suggestion to convert to JPEG, PNG, or BMP
  - Example: "Image format WEBP not supported. Allowed: {'png', 'jpg', 'bmp', 'jpeg'}. Please convert to JPEG, PNG, or BMP format."
- **Image too large**: Returns 400 error (default max 10MB)
- **Roboflow API error**: Returns detailed error response including HTTP status code and response text
- **Missing credentials**: Service fails to start with clear error message
- **No detections**: Returns 200 success with empty detections list and reasoning explanation

## Logging

The service logs important events:
- Startup and configuration validation
- Image processing steps
- API calls and responses
- Errors with full stack traces

Check console output for detailed logs, or configure file logging as needed.

## Performance Considerations

- Image processing is done sequentially in batch requests
- Roboflow API calls have a 10-second timeout (configurable via `ROBOFLOW_TIMEOUT`)
- Demo mode noise suppression is lightweight (O(n) filtering)
- Consider implementing request queuing for high-volume scenarios
- Cache Roboflow responses if identical images are processed frequently
- Noise suppression and demo filtering add minimal overhead (< 1ms typically)

## Security

- CORS is enabled for all origins (configure as needed for production)
- API keys should be stored in environment variables (.env file)
- Never commit .env file to version control
- Consider adding authentication/authorization for production deployment

## Troubleshooting

### Service won't start
- Check Python version (3.8+)
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check if port 8000 is available
- Verify Roboflow credentials are set in `.env`

### Roboflow API errors
- Verify API key and project ID in `.env`
- Check Roboflow project exists and has valid model version
- Verify internet connectivity
- Check Roboflow API status
- HTTP error includes status code and response text for debugging

### No detections returned
- Check the `reason` field in the response for explanation
- Lower `confidence_threshold` value if too many are being filtered
- Disable demo mode default severity filter in production mode
- Verify Roboflow model is trained correctly
- Check image quality and format (JPEG, PNG, BMP)
- Test with sample images from `sample_images/` directory

### PIL import error
- Reinstall Pillow: `pip install --upgrade Pillow`
- Reload VS Code window (Ctrl+Shift+P, then "Developer: Reload Window")

### Bounding box validation
- All bbox dimensions are automatically clamped to valid ranges
- Width and height are constrained to [0, image_dimension]
- Negative or oversized dimensions are handled safely

## Type Safety & Validation

The service uses Pydantic models for strict type validation:

**BoundingBox Model:**
```python
class BoundingBox(BaseModel):
    x: float  # X coordinate of center
    y: float  # Y coordinate of center
    width: float  # Width in pixels
    height: float  # Height in pixels
```

**ImageInfo Model:**
```python
class ImageInfo(BaseModel):
    width: int  # Image width
    height: int  # Image height
    area: int  # Total area
    filename: Optional[str]  # Original filename
```

**Severity Type:**
```python
severity: Literal["low", "medium", "high", "critical"]
```

All invalid data is rejected with clear validation errors.

## Recent Enhancements

### Version 1.1 - Demo Robustness & Type Safety
- ✅ Strong type validation with Pydantic models
- ✅ Noise suppression for demo mode (removes tiny bboxes < 0.2% of image)
- ✅ Default severity filtering in demo mode
- ✅ Explicit reasoning in responses when no detections found
- ✅ Improved error messages with format conversion suggestions
- ✅ HTTP error details (status code + response text)
- ✅ Bounding box clamping for safety
- ✅ Configurable Roboflow timeout
- ✅ New test_demo.py script for validating enhancements

## License

This project is provided as-is for pothole detection applications.

## Support

For issues with:
- **FastAPI**: https://fastapi.tiangolo.com/
- **Roboflow**: https://docs.roboflow.com/
- **Pydantic**: https://docs.pydantic.dev/
- **Python**: https://docs.python.org/
