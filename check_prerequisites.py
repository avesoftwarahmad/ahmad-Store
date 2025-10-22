"""
Pre-flight check for LLM server setup
Run this before starting to ensure everything is ready
"""

import sys
import subprocess
import platform

def check_python_version():
    """Check Python version"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"  ✅ Python {version.major}.{version.minor}.{version.micro} (OK)")
        return True
    else:
        print(f"  ❌ Python {version.major}.{version.minor}.{version.micro} (Need 3.8+)")
        return False

def check_pip():
    """Check if pip is available"""
    print("Checking pip...")
    try:
        result = subprocess.run(['pip', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  ✅ pip is installed")
            return True
        else:
            print(f"  ❌ pip not found")
            return False
    except:
        print(f"  ❌ pip not found")
        return False

def check_package(package_name):
    """Check if a Python package is installed"""
    try:
        __import__(package_name)
        return True
    except ImportError:
        return False

def check_packages():
    """Check required Python packages"""
    print("Checking Python packages...")
    
    required_packages = {
        'transformers': 'transformers',
        'torch': 'torch',
        'sentence_transformers': 'sentence-transformers',
        'faiss': 'faiss-cpu',
        'flask': 'flask',
        'flask_cors': 'flask-cors',
        'pyngrok': 'pyngrok',
        'numpy': 'numpy',
        'requests': 'requests'
    }
    
    missing = []
    for import_name, package_name in required_packages.items():
        if check_package(import_name):
            print(f"  ✅ {package_name}")
        else:
            print(f"  ❌ {package_name} (not installed)")
            missing.append(package_name)
    
    return len(missing) == 0, missing

def check_disk_space():
    """Check available disk space"""
    print("Checking disk space...")
    try:
        import shutil
        total, used, free = shutil.disk_usage("/")
        free_gb = free // (2**30)  # Convert to GB
        
        if free_gb >= 5:
            print(f"  ✅ {free_gb}GB available (Need 5GB+)")
            return True
        else:
            print(f"  ⚠️  {free_gb}GB available (Recommended: 5GB+)")
            return False
    except:
        print(f"  ⚠️  Could not check disk space")
        return True  # Don't fail on this

def check_ram():
    """Check available RAM"""
    print("Checking RAM...")
    try:
        import psutil
        ram_gb = psutil.virtual_memory().total // (2**30)
        
        if ram_gb >= 8:
            print(f"  ✅ {ram_gb}GB RAM (OK)")
            return True
        else:
            print(f"  ⚠️  {ram_gb}GB RAM (Recommended: 8GB+)")
            return False
    except ImportError:
        print(f"  ⚠️  psutil not installed, cannot check RAM")
        print(f"     (This is optional, install with: pip install psutil)")
        return True  # Don't fail on this

def check_internet():
    """Check internet connectivity"""
    print("Checking internet connection...")
    try:
        import urllib.request
        urllib.request.urlopen('https://www.google.com', timeout=5)
        print(f"  ✅ Internet connected")
        return True
    except:
        print(f"  ❌ No internet connection (needed for model download)")
        return False

def check_ngrok_token():
    """Check if user has ngrok token ready"""
    print("Checking ngrok setup...")
    print(f"  ℹ️  You will need a ngrok auth token")
    print(f"     Get it from: https://dashboard.ngrok.com/get-started/your-authtoken")
    
    response = input("\n  Do you have your ngrok token ready? (y/n): ").strip().lower()
    if response == 'y':
        print(f"  ✅ Ngrok token ready")
        return True
    else:
        print(f"  ⚠️  Please get your ngrok token before starting")
        print(f"     Visit: https://dashboard.ngrok.com/get-started/your-authtoken")
        return False

def main():
    print("="*70)
    print("🔍 PRE-FLIGHT CHECK FOR LLM SERVER")
    print("="*70)
    print()
    
    print(f"System: {platform.system()} {platform.release()}")
    print(f"Platform: {platform.platform()}")
    print()
    
    checks = []
    
    # Essential checks
    checks.append(("Python Version", check_python_version()))
    checks.append(("pip", check_pip()))
    
    packages_ok, missing = check_packages()
    checks.append(("Python Packages", packages_ok))
    
    # Optional but recommended checks
    checks.append(("Disk Space", check_disk_space()))
    checks.append(("RAM", check_ram()))
    checks.append(("Internet", check_internet()))
    checks.append(("Ngrok Token", check_ngrok_token()))
    
    print()
    print("="*70)
    print("📊 SUMMARY")
    print("="*70)
    
    for name, result in checks:
        status = "✅" if result else "❌"
        print(f"{status} {name}")
    
    print()
    
    # Check if critical requirements are met
    critical_passed = checks[0][1] and checks[1][1]  # Python and pip
    
    if not packages_ok:
        print("⚠️  MISSING PACKAGES")
        print("="*70)
        print("Install missing packages with:")
        print()
        print("  pip install -r llm_requirements.txt")
        print()
        print("Or install individually:")
        for package in missing:
            print(f"  pip install {package}")
        print()
    
    if critical_passed:
        if packages_ok:
            print("✅ ALL CRITICAL REQUIREMENTS MET!")
            print("="*70)
            print()
            print("🚀 You're ready to start the LLM server!")
            print()
            print("Next steps:")
            print("  1. Run: python llm_server_ngrok.py")
            print("  2. Enter your ngrok token when prompted")
            print("  3. Copy the public URL")
            print("  4. Test with: python test_llm_endpoint.py")
            print()
        else:
            print("⚠️  PACKAGES NEED TO BE INSTALLED")
            print("="*70)
            print()
            print("Run this command first:")
            print("  pip install -r llm_requirements.txt")
            print()
            print("Then run this check again:")
            print("  python check_prerequisites.py")
            print()
    else:
        print("❌ CRITICAL REQUIREMENTS NOT MET")
        print("="*70)
        print()
        if not checks[0][1]:
            print("Install Python 3.8 or higher:")
            print("  https://www.python.org/downloads/")
        if not checks[1][1]:
            print("Install pip (usually comes with Python)")
        print()
    
    print("="*70)
    print()
    
    return critical_passed and packages_ok

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

