import base64
import io
import requests
from PIL import Image
from typing import Tuple, List, Dict, Optional
from config import (
    ROBOFLOW_API_KEY,
    ROBOFLOW_PROJECT_ID,
    ROBOFLOW_MODEL_VERSION,
    ROBOFLOW_API_URL,
    ROBOFLOW_TIMEOUT,
    SEVERITY_THRESHOLDS,
    MAX_IMAGE_SIZE,
    ALLOWED_FORMATS,
    DEMO_MIN_BBOX_AREA_PERCENT
)
from models import Detection

def validate_image(image_data: bytes) -> Tuple[bool, Optional[str]]:
    """
    Validate image size and format
    Returns: (is_valid, error_message)
    """
    if len(image_data) > MAX_IMAGE_SIZE:
        return False, f"Image size exceeds maximum allowed size of {MAX_IMAGE_SIZE} bytes"
    
    try:
        img = Image.open(io.BytesIO(image_data))
        if img.format.lower() not in ALLOWED_FORMATS:
            return False, f"Image format {img.format} not supported. Allowed: {ALLOWED_FORMATS}"
        return True, None
    except Exception as e:
        return False, f"Invalid image: {str(e)}"

def get_image_dimensions(image_data: bytes) -> Tuple[int, int]:
    """Get image dimensions (width, height)"""
    img = Image.open(io.BytesIO(image_data))
    return img.size

def send_to_roboflow(image_data: bytes) -> Dict:
    """
    Send image to Roboflow API for pothole detection
    Returns: Roboflow API response
    """
    try:
        # Encode image to base64
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        # Prepare request
        url = f"{ROBOFLOW_API_URL}/{ROBOFLOW_PROJECT_ID}/{ROBOFLOW_MODEL_VERSION}"
        params = {
            "api_key": ROBOFLOW_API_KEY,
            "name": "inference_image"
        }
        
        # Send image as base64
        response = requests.post(
            url,
            data=image_base64,
            params=params,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=ROBOFLOW_TIMEOUT
        )
        
        response.raise_for_status()
        return response.json()
    
    except requests.exceptions.HTTPError as e:
        raise Exception(f"Roboflow API error (HTTP {e.response.status_code}): {e.response.text}")
    except requests.exceptions.RequestException as e:
        raise Exception(f"Roboflow API error: {str(e)}")
    except Exception as e:
        raise Exception(f"Error processing Roboflow response: {str(e)}")

def calculate_severity(bbox_area: float, image_area: float) -> Tuple[str, float]:
    """
    Calculate severity level based on bounding box area as percentage of image area.
    Thresholds are treated as upper bounds:
    - area < low threshold → "low"
    - area < medium threshold → "medium"
    - area < high threshold → "high"
    - area >= high threshold → "critical"
    Returns: (severity_level, normalized_severity_score)
    """
    if image_area == 0:
        return "low", 0.0
    
    area_percentage = bbox_area / image_area
    severity_score = min(area_percentage, 1.0)  # Normalize to 0-1
    
    # Determine severity level using thresholds as upper bounds
    if area_percentage < SEVERITY_THRESHOLDS["low"]:
        severity = "low"
    elif area_percentage < SEVERITY_THRESHOLDS["medium"]:
        severity = "medium"
    elif area_percentage < SEVERITY_THRESHOLDS["high"]:
        severity = "high"
    else:
        severity = "critical"
    
    return severity, severity_score

def parse_roboflow_detections(
    roboflow_response: Dict,
    image_dimensions: Tuple[int, int],
    confidence_threshold: float = 0.5
) -> List[Detection]:
    """
    Parse Roboflow API response and convert to Detection objects
    Filters by confidence and assigns severity
    """
    detections = []
    image_width, image_height = image_dimensions
    image_area = image_width * image_height
    
    # Extract predictions from response
    predictions = roboflow_response.get("predictions", [])
    
    for pred in predictions:
        # Filter by confidence
        confidence = float(pred.get("confidence", 0))
        if confidence < confidence_threshold:
            continue
        
        # Extract bounding box
        x = float(pred.get("x", 0))
        y = float(pred.get("y", 0))
        width = float(pred.get("width", 0))
        height = float(pred.get("height", 0))
        
        # Clamp bounding box dimensions to valid range
        width = max(0.0, min(width, image_width))
        height = max(0.0, min(height, image_height))
        
        # Calculate bbox area
        bbox_area = width * height
        
        # Calculate severity
        severity, severity_score = calculate_severity(bbox_area, image_area)
        
        # Create Detection object
        detection = Detection(
            class_name=pred.get("class", "pothole"),
            confidence=confidence,
            bbox={
                "x": x,
                "y": y,
                "width": width,
                "height": height
            },
            bbox_area=bbox_area,
            severity=severity,
            severity_score=severity_score
        )
        
        detections.append(detection)
    
    return detections

def filter_detections_by_severity(
    detections: List[Detection],
    severity_filter: Optional[str]
) -> List[Detection]:
    """Filter detections by severity level. Keeps detections with severity equal to or higher than the requested level."""
    if not severity_filter:
        return detections
    
    severity_levels = ["low", "medium", "high", "critical"]
    if severity_filter not in severity_levels:
        return detections
    
    # Get index of filter level
    filter_index = severity_levels.index(severity_filter)
    
    # Keep detections with equal or higher severity
    return [d for d in detections if severity_levels.index(d.severity) >= filter_index]

def suppress_noisy_detections(
    detections: List[Detection],
    image_area: float,
    min_bbox_area_percent: float = DEMO_MIN_BBOX_AREA_PERCENT
) -> Tuple[List[Detection], int]:
    """
    Suppress very small bounding boxes that are likely noise.
    
    Returns: (filtered_detections, suppressed_count)
    """
    if image_area == 0:
        return detections, 0
    
    min_bbox_area = image_area * min_bbox_area_percent
    suppressed_count = 0
    filtered = []
    
    for detection in detections:
        if detection.bbox_area >= min_bbox_area:
            filtered.append(detection)
        else:
            suppressed_count += 1
    
    return filtered, suppressed_count
