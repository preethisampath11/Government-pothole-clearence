"""
Utility script to verify the service setup and dependencies
"""
import sys
import subprocess

def check_python_version():
    """Check if Python version is 3.8 or higher"""
    version = sys.version_info
    print(f"Python Version: {version.major}.{version.minor}.{version.micro}")
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("⚠️  Python 3.8+ required")
        return False
    print("✓ Python version OK")
    return True

def check_dependencies():
    """Check if all required packages are installed"""
    required_packages = {
        'fastapi': 'FastAPI',
        'uvicorn': 'Uvicorn',
        'pydantic': 'Pydantic',
        'requests': 'Requests',
        'PIL': 'Pillow',
        'dotenv': 'python-dotenv',
        'numpy': 'NumPy'
    }
    
    print("\nChecking dependencies:")
    all_ok = True
    
    for module, name in required_packages.items():
        try:
            __import__(module)
            print(f"✓ {name}")
        except ImportError:
            print(f"✗ {name} - NOT INSTALLED")
            all_ok = False
    
    return all_ok

def check_environment():
    """Check if .env file exists"""
    from pathlib import Path
    
    print("\nChecking environment:")
    env_file = Path(".env")
    
    if env_file.exists():
        print("✓ .env file exists")
        
        # Check for required keys
        with open(".env") as f:
            content = f.read()
            if "ROBOFLOW_API_KEY" in content and "ROBOFLOW_API_KEY=your_" not in content:
                print("✓ ROBOFLOW_API_KEY configured")
            else:
                print("✗ ROBOFLOW_API_KEY not configured")
            
            if "ROBOFLOW_PROJECT_ID" in content and "ROBOFLOW_PROJECT_ID=your_" not in content:
                print("✓ ROBOFLOW_PROJECT_ID configured")
            else:
                print("✗ ROBOFLOW_PROJECT_ID not configured")
    else:
        print("✗ .env file not found")
        print("  → Copy .env.example to .env and configure credentials")
        return False
    
    return True

def main():
    print("=" * 50)
    print("Pothole Detection Service Setup Verification")
    print("=" * 50)
    
    checks = [
        ("Python Version", check_python_version()),
        ("Dependencies", check_dependencies()),
        ("Environment", check_environment())
    ]
    
    print("\n" + "=" * 50)
    print("Verification Summary:")
    print("=" * 50)
    
    all_passed = True
    for name, result in checks:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{name}: {status}")
        if not result:
            all_passed = False
    
    print("=" * 50)
    
    if all_passed:
        print("\n✓ All checks passed! Ready to start the service.")
        print("\nTo start the service, run:")
        print("  python main.py")
        print("\nThen access the API documentation at:")
        print("  http://localhost:8000/docs")
    else:
        print("\n✗ Some checks failed. Please fix the issues above.")
        print("\nTo install dependencies:")
        print("  pip install -r requirements.txt")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
