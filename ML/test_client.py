"""
Example client script to test the Pothole Detection service
"""
import requests
import json
from pathlib import Path

# Service URL
SERVICE_URL = "http://localhost:8000"

def test_health_check():
    """Test health check endpoint"""
    print("\n=== Testing Health Check ===")
    response = requests.get(f"{SERVICE_URL}/health")
    print(response.json())

def test_single_inference(image_path: str, confidence_threshold: float = 0.5):
    """Test single image inference"""
    print(f"\n=== Testing Single Image Inference ===")
    
    with open(image_path, "rb") as f:
        files = {"file": f}
        data = {
            "confidence_threshold": confidence_threshold,
            "severity_filter": None
        }
        
        response = requests.post(
            f"{SERVICE_URL}/infer",
            files=files,
            data=data
        )
        
        result = response.json()
        print(json.dumps(result, indent=2))
        return result

def test_inference_with_severity_filter(image_path: str, severity_filter: str = "medium"):
    """Test inference with severity filtering"""
    print(f"\n=== Testing Inference with Severity Filter: {severity_filter} ===")
    
    with open(image_path, "rb") as f:
        files = {"file": f}
        data = {
            "confidence_threshold": 0.5,
            "severity_filter": severity_filter
        }
        
        response = requests.post(
            f"{SERVICE_URL}/infer",
            files=files,
            data=data
        )
        
        result = response.json()
        print(json.dumps(result, indent=2))
        return result

def test_batch_inference(image_paths: list, confidence_threshold: float = 0.5):
    """Test batch image inference"""
    print(f"\n=== Testing Batch Inference ({len(image_paths)} images) ===")
    
    files = [("files", open(path, "rb")) for path in image_paths]
    data = {"confidence_threshold": confidence_threshold}
    
    response = requests.post(
        f"{SERVICE_URL}/batch_infer",
        files=files,
        data=data
    )
    
    result = response.json()
    print(json.dumps(result, indent=2))
    
    # Close files
    for _, file_obj in files:
        file_obj.close()
    
    return result

def test_config():
    """Test config endpoint"""
    print("\n=== Testing Config Endpoint ===")
    response = requests.get(f"{SERVICE_URL}/config")
    print(json.dumps(response.json(), indent=2))

if __name__ == "__main__":
    # Get sample images
    sample_images_dir = Path("sample_images")
    sample_images = list(sample_images_dir.glob("*.jfif")) + list(sample_images_dir.glob("*.jpg")) + list(sample_images_dir.glob("*.png"))
    
    if not sample_images:
        print("No sample images found in sample_images directory")
        print("\nUsage: Place image files in sample_images/ directory")
        exit(1)
    
    # Run tests
    try:
        test_health_check()
        test_config()
        
        if sample_images:
            test_single_inference(str(sample_images[0]))
            test_inference_with_severity_filter(str(sample_images[0]), "medium")
            
            if len(sample_images) > 1:
                test_batch_inference([str(img) for img in sample_images[:3]])
    
    except requests.exceptions.ConnectionError:
        print("\nError: Could not connect to service.")
        print(f"Make sure the service is running at {SERVICE_URL}")
        print("\nTo start the service:")
        print("  python main.py")
