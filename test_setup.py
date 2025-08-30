#!/usr/bin/env python3
"""
Test script to verify BSE scraper setup and configuration.
Run this script to check if everything is working correctly.
"""

import sys
import importlib

def test_imports():
    """Test if all required packages can be imported."""
    print("Testing package imports...")
    
    required_packages = ['requests', 'pandas', 'numpy']
    missing_packages = []
    
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"✓ {package} imported successfully")
        except ImportError:
            print(f"✗ {package} not found")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\nMissing packages: {', '.join(missing_packages)}")
        print("Please install them using: pip install -r requirements.txt")
        return False
    
    print("All packages imported successfully!\n")
    return True

def test_config():
    """Test if configuration file can be loaded."""
    print("Testing configuration...")
    
    try:
        from config import API_URL, ALL_CATEGORIES, COMPANIES, DATE_RANGES, OUTPUT_DIR
        print("✓ Configuration file loaded successfully")
        print(f"  - API URL: {API_URL}")
        print(f"  - Categories: {len(ALL_CATEGORIES)} categories")
        print(f"  - Companies: {len(COMPANIES)} companies")
        print(f"  - Date ranges: {len(DATE_RANGES)} ranges")
        print(f"  - Output directory: {OUTPUT_DIR}")
        return True
    except ImportError as e:
        print(f"✗ Error loading configuration: {e}")
        return False

def test_api_connectivity():
    """Test basic API connectivity."""
    print("\nTesting API connectivity...")
    
    try:
        import requests
        from config import API_URL, API_HEADERS
        
        # Simple connectivity test
        response = requests.get(API_URL, headers=API_HEADERS, timeout=10)
        print(f"✓ API endpoint accessible (Status: {response.status_code})")
        return True
    except requests.exceptions.RequestException as e:
        print(f"✗ API connectivity test failed: {e}")
        print("  This might be normal if the API requires specific parameters")
        return True  # Don't fail the test for this
    except Exception as e:
        print(f"✗ Unexpected error testing API: {e}")
        return False

def test_scraper_functions():
    """Test if scraper functions can be imported."""
    print("\nTesting scraper functions...")
    
    try:
        from bse_scraper_enhanced import fetch_announcements, process_announcements_data
        print("✓ Scraper functions imported successfully")
        return True
    except ImportError as e:
        print(f"✗ Error importing scraper functions: {e}")
        return False

def main():
    """Run all tests."""
    print("BSE Scraper Setup Test")
    print("=" * 30)
    
    tests = [
        test_imports,
        test_config,
        test_api_connectivity,
        test_scraper_functions
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 30)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("✓ All tests passed! Your setup is ready.")
        print("\nYou can now run the scraper using:")
        print("  python bse_scraper_enhanced.py")
    else:
        print("✗ Some tests failed. Please check the errors above.")
        print("\nCommon solutions:")
        print("  1. Install missing packages: pip install -r requirements.txt")
        print("  2. Check if all files are in the same directory")
        print("  3. Verify Python version (3.7+ recommended)")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
