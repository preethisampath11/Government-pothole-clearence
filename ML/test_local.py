"""
Local test script to test pothole detection on sample images without running the server
"""
import json
import sys
from pathlib import Path
from utils import (
    validate_image,
    get_image_dimensions,
    send_to_roboflow,
    parse_roboflow_detections,
    filter_detections_by_severity,
    suppress_noisy_detections
)
from config import DEMO_MIN_BBOX_AREA_PERCENT

# Handle emoji output safely on Windows
def safe_print(text):
    """Print text safely, replacing emoji for Windows console"""
    text = text.replace("✓", "[OK]").replace("❌", "[ERROR]").replace("=", "=")
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode('utf-8', errors='replace').decode('utf-8'))

def test_sample_images():
    """Test all sample images"""
    sample_dir = Path("sample_images")
    
    # Find all image files
    image_files = list(sample_dir.glob("*.jfif")) + list(sample_dir.glob("*.jpg")) + list(sample_dir.glob("*.png")) + list(sample_dir.glob("*.webp"))
    
    if not image_files:
        safe_print("No sample images found!")
        return
    
    safe_print(f"Found {len(image_files)} sample images\n")
    
    for image_path in image_files:
        safe_print(f"{'='*60}")
        safe_print(f"Testing: {image_path.name}")
        safe_print(f"{'='*60}")
        
        try:
            # Read image
            with open(image_path, "rb") as f:
                image_data = f.read()
            
            # Validate image
            is_valid, error_msg = validate_image(image_data)
            if not is_valid:
                safe_print(f"[ERROR] Validation failed: {error_msg}")
                continue
            
            safe_print(f"[OK] Image validation passed ({len(image_data)} bytes)")
            
            # Get dimensions
            width, height = get_image_dimensions(image_data)
            safe_print(f"[OK] Image dimensions: {width}x{height}")
            
            # Send to Roboflow
            safe_print("Sending to Roboflow API...")
            response = send_to_roboflow(image_data)
            safe_print(f"[OK] Roboflow response received")
            
            # Parse detections
            detections = parse_roboflow_detections(response, (width, height), confidence_threshold=0.5)
            safe_print(f"[OK] Found {len(detections)} detections (confidence > 0.5)")
            
            # Apply noise suppression
            image_area = width * height
            detections_before_suppression = len(detections)
            detections, suppressed_count = suppress_noisy_detections(detections, image_area, DEMO_MIN_BBOX_AREA_PERCENT)
            if suppressed_count > 0:
                safe_print(f"[OK] Noise suppression: removed {suppressed_count} tiny detections (< {DEMO_MIN_BBOX_AREA_PERCENT:.3%} of image)")
            
            # Show results
            if detections:
                for i, det in enumerate(detections, 1):
                    safe_print(f"\n  Detection {i}:")
                    safe_print(f"    Class: {det.class_name}")
                    safe_print(f"    Confidence: {det.confidence:.2%}")
                    safe_print(f"    Severity: {det.severity} ({det.severity_score:.2%})")
                    safe_print(f"    BBox: x={det.bbox.x:.1f}, y={det.bbox.y:.1f}, w={det.bbox.width:.1f}, h={det.bbox.height:.1f}")
            else:
                reason = f"No detections above noise threshold" if detections_before_suppression > 0 else "No potholes detected"
                safe_print(f"  {reason}")
            
        except Exception as e:
            safe_print(f"[ERROR] {str(e)}")
        
        safe_print("")

if __name__ == "__main__":
    test_sample_images()
