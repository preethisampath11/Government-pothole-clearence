import os
from dotenv import load_dotenv

load_dotenv()

# ============================================================================
# Roboflow Configuration
# ============================================================================
ROBOFLOW_API_KEY = os.getenv("ROBOFLOW_API_KEY", "")
ROBOFLOW_PROJECT_ID = os.getenv("ROBOFLOW_PROJECT_ID", "")
ROBOFLOW_MODEL_VERSION = os.getenv("ROBOFLOW_MODEL_VERSION", "1")
ROBOFLOW_API_URL = "https://detect.roboflow.com"

# Roboflow API request timeout in seconds
ROBOFLOW_TIMEOUT = int(os.getenv("ROBOFLOW_TIMEOUT", "10"))

# ============================================================================
# Service Configuration
# ============================================================================
MAX_IMAGE_SIZE = int(os.getenv("MAX_IMAGE_SIZE", "10485760"))  # 10MB default
ALLOWED_FORMATS = {"jpeg", "jpg", "png", "bmp"}

# Default confidence threshold for filtering low-confidence detections
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.5"))

# Model metadata source identifier
MODEL_SOURCE = os.getenv("MODEL_SOURCE", "roboflow-pretrained")

# ============================================================================
# Run Mode Configuration
# ============================================================================
# Supported values: "demo" (development/testing) or "prod" (production)
RUN_MODE = os.getenv("RUN_MODE", "demo")

# Validate RUN_MODE
VALID_RUN_MODES = {"demo", "prod"}
if RUN_MODE not in VALID_RUN_MODES:
    raise ValueError(f"Invalid RUN_MODE '{RUN_MODE}'. Must be one of: {VALID_RUN_MODES}")

# ============================================================================
# Demo Mode Configuration
# ============================================================================
# Default severity filter for demo mode (if no filter specified in request)
# Set to None to disable, or use: "low", "medium", "high", "critical"
DEMO_DEFAULT_SEVERITY_FILTER = os.getenv("DEMO_DEFAULT_SEVERITY_FILTER", "medium")

# Minimum bounding box area as percentage of image area to avoid noise in demo
# Example: 0.002 = 0.2% of image area
DEMO_MIN_BBOX_AREA_PERCENT = float(os.getenv("DEMO_MIN_BBOX_AREA_PERCENT", "0.002"))

# ============================================================================
# Severity Thresholds
# ============================================================================
# Based on bbox area as percentage of image area
# Adjust these based on your requirements
SEVERITY_THRESHOLDS = {
    "low": 0.01,        # < 1% of image
    "medium": 0.05,     # < 5% of image
    "high": 0.15,       # < 15% of image
    "critical": 1.0     # >= 15% of image
}

# ============================================================================
# Server Configuration
# ============================================================================
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
