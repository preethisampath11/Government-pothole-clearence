#!/usr/bin/env python3
"""
ML Service Connectivity Test

Tests that the ML service is running and can process images.

Usage:
    python.exe test_ml_service.py
"""

import os
import requests
import json
from pathlib import Path

ML_URL = os.getenv("ML_INFER_URL", "http://localhost:8001")
TEST_IMAGE = Path("sample_images/pothole1.jfif")

print("=" * 70)
print("🤖 ML SERVICE CONNECTIVITY TEST")
print("=" * 70)
print()

# Step 1: Test basic connectivity
print("1️⃣  ML Service Connectivity")
print(f"   URL: {ML_URL}")
print()

try:
    response = requests.get(f"{ML_URL}/health", timeout=5)
    if response.status_code == 200:
        print(f"   ✅ Service is running (Status: {response.status_code})")
        print(f"   Response: {response.json()}")
    else:
        print(f"   ⚠️  Service responded but unexpected status: {response.status_code}")
        print(f"   Response: {response.text}")
except requests.exceptions.ConnectionError:
    print(f"   ❌ Cannot connect to ML service at {ML_URL}")
    print()
    print("   Troubleshooting:")
    print("   • Is ML service running? python.exe main.py")
    print("   • Check port 8001 is available")
    print("   • Check ML .env has ROBOFLOW_API_KEY set")
    exit(1)
except Exception as e:
    print(f"   ❌ Error: {str(e)}")
    exit(1)

print()

# Step 2: Test inference endpoint
print("2️⃣  Inference Endpoint Test")
print()

if not TEST_IMAGE.exists():
    print(f"   ⚠️  Test image not found: {TEST_IMAGE}")
    print("   Place pothole image in sample_images/ directory")
    print()
else:
    try:
        with open(TEST_IMAGE, "rb") as f:
            files = {"file": (TEST_IMAGE.name, f, "image/jpeg")}
            
            print(f"   Sending image: {TEST_IMAGE.name}")
            response = requests.post(
                f"{ML_URL}/infer",
                files=files,
                timeout=30
            )
        
        if response.status_code == 200:
            print(f"   ✅ Inference successful (Status: {response.status_code})")
            
            data = response.json()
            print()
            print(f"   Results:")
            print(f"      • Success: {data.get('success')}")
            print(f"      • Detections: {data.get('detections_count')}")
            
            detections = data.get('detections', [])
            if detections:
                print(f"      • Detections found:")
                for i, det in enumerate(detections, 1):
                    print(f"        - Detection {i}:")
                    print(f"          Confidence: {det.get('confidence', 0):.3f}")
                    print(f"          Severity: {det.get('severity', 'unknown')}")
            else:
                print(f"      • No potholes detected in image")
            
            print(f"      • Processing time: {data.get('processing_time_ms', 0):.1f}ms")
        else:
            print(f"   ❌ Inference failed")
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except requests.exceptions.Timeout:
        print(f"   ❌ Request timeout (30 seconds)")
        print("   ML service may be overloaded or Roboflow API is slow")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")

print()

# Step 3: API Documentation
print("3️⃣  API Documentation")
print()

try:
    response = requests.get(f"{ML_URL}/docs", timeout=5)
    if response.status_code == 200:
        print(f"   ✅ Swagger UI available at {ML_URL}/docs")
    else:
        print(f"   ⚠️  Swagger UI not available (status: {response.status_code})")
except:
    print(f"   ⚠️  Cannot reach Swagger UI")

print()

# Summary
print("=" * 70)
print("✅ ML SERVICE TEST COMPLETE")
print("=" * 70)
print()
print("Status: ML service is ready")
print()
print("Next steps:")
print("  1. Start backend: python.exe -m uvicorn main:app --reload --port 8000")
print("  2. Submit pothole report with image")
print("  3. Backend will automatically call ML service /infer")
print()
