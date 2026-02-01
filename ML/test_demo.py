"""
Test script for demo robustness enhancements
Tests: noise suppression, severity filtering, and reasoning
"""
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

def test_demo_enhancements():
    """Test all demo robustness enhancements"""
    sample_dir = Path("sample_images")
    
    # Find image files
    image_files = sorted(list(sample_dir.glob("*.jfif")) + list(sample_dir.glob("*.jpg")) + list(sample_dir.glob("*.png")))
    
    if not image_files:
        print("No sample images found!")
        return
    
    print(f"\n{'='*70}")
    print(f"TESTING DEMO ROBUSTNESS ENHANCEMENTS")
    print(f"{'='*70}")
    print(f"Found {len(image_files)} images to test\n")
    
    total_processed = 0
    total_errors = 0
    
    for image_path in image_files:
        print(f"{'-'*70}")
        print(f"File: {image_path.name}")
        print(f"{'-'*70}")
        
        try:
            total_processed += 1
            
            # Read and validate
            with open(image_path, "rb") as f:
                image_data = f.read()
            
            is_valid, error_msg = validate_image(image_data)
            if not is_valid:
                print(f"  [VALIDATION ERROR] {error_msg}")
                if "format" in error_msg.lower():
                    print(f"  -> Suggested: Convert to JPEG, PNG, or BMP format")
                total_errors += 1
                continue
            
            # Get dimensions
            width, height = get_image_dimensions(image_data)
            image_area = width * height
            print(f"  Image Size: {width}x{height} ({image_area} pixels)")
            
            # Send to Roboflow
            response = send_to_roboflow(image_data)
            raw_detections = len(response.get('predictions', []))
            print(f"  Raw Detections: {raw_detections}")
            
            # Parse with confidence filtering
            detections = parse_roboflow_detections(response, (width, height), confidence_threshold=0.5)
            print(f"  After Confidence Filter (>0.5): {len(detections)}")
            
            # Apply noise suppression (demo feature)
            before_suppression = len(detections)
            detections, suppressed = suppress_noisy_detections(detections, image_area, DEMO_MIN_BBOX_AREA_PERCENT)
            if suppressed > 0:
                print(f"  After Noise Suppression (>{DEMO_MIN_BBOX_AREA_PERCENT:.3%}): {len(detections)} (removed {suppressed} tiny bboxes)")
            
            # Show sample detections
            if detections:
                print(f"\n  Top Detections:")
                for i, det in enumerate(detections[:3], 1):
                    print(f"    [{i}] Confidence: {det.confidence:.1%} | Severity: {det.severity:8} ({det.severity_score:.1%}) | Area: {det.bbox_area:.0f}px")
                if len(detections) > 3:
                    print(f"    ... and {len(detections)-3} more")
            else:
                # Provide reasoning
                if raw_detections > 0 and before_suppression == 0:
                    reason = "All detections filtered out (confidence < 0.5)"
                elif raw_detections > 0:
                    reason = "All detections below noise threshold"
                else:
                    reason = "No potholes detected in image"
                print(f"\n  RESULT: No detections")
                print(f"  Reason: {reason}")
            
            print(f"  Status: OK")
            
        except Exception as e:
            print(f"  [ERROR] {str(e)}")
            total_errors += 1
        
        print()
    
    # Summary
    print(f"{'='*70}")
    print(f"SUMMARY")
    print(f"{'='*70}")
    print(f"Total Images Processed: {total_processed}")
    print(f"Successful: {total_processed - total_errors}")
    print(f"Failed: {total_errors}")
    print(f"Success Rate: {((total_processed - total_errors) / total_processed * 100):.1f}%")
    print()

if __name__ == "__main__":
    test_demo_enhancements()
