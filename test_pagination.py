#!/usr/bin/env python3
"""
Test script to demonstrate pagination control
This script shows how to limit the number of pages and announcements fetched.
"""

import sys
import os
from datetime import datetime

# Import scraper functions
try:
    from bse_scraper_enhanced import fetch_announcements, process_announcements_data
    from config import *
except ImportError as e:
    print(f"Error importing scraper modules: {e}")
    sys.exit(1)

def test_unlimited_pagination():
    """Test with unlimited pagination (default)"""
    print("=== Testing Unlimited Pagination ===")
    
    # Reset to unlimited
    global MAX_PAGES_PER_REQUEST, MAX_ANNOUNCEMENTS_PER_REQUEST
    MAX_PAGES_PER_REQUEST = 0
    MAX_ANNOUNCEMENTS_PER_REQUEST = 0
    
    print("Fetching all available pages...")
    data = fetch_announcements(
        category="Result",
        subcategory="",
        company="500325",  # Reliance Industries
        from_date="20250101",
        to_date="20250131",
        announcement_type="C"
    )
    
    print(f"Total announcements fetched: {len(data)}")
    return data

def test_limited_pages():
    """Test with limited pages"""
    print("\n=== Testing Limited Pages (3 pages max) ===")
    
    # Set page limit
    global MAX_PAGES_PER_REQUEST, MAX_ANNOUNCEMENTS_PER_REQUEST
    MAX_PAGES_PER_REQUEST = 3
    MAX_ANNOUNCEMENTS_PER_REQUEST = 0
    
    print("Fetching maximum 3 pages...")
    data = fetch_announcements(
        category="Result",
        subcategory="",
        company="500325",  # Reliance Industries
        from_date="20250101",
        to_date="20250131",
        announcement_type="C"
    )
    
    print(f"Total announcements fetched: {len(data)}")
    return data

def test_limited_announcements():
    """Test with limited announcements"""
    print("\n=== Testing Limited Announcements (50 max) ===")
    
    # Set announcements limit
    global MAX_PAGES_PER_REQUEST, MAX_ANNOUNCEMENTS_PER_REQUEST
    MAX_PAGES_PER_REQUEST = 0
    MAX_ANNOUNCEMENTS_PER_REQUEST = 50
    
    print("Fetching maximum 50 announcements...")
    data = fetch_announcements(
        category="Result",
        subcategory="",
        company="500325",  # Reliance Industries
        from_date="20250101",
        to_date="20250131",
        announcement_type="C"
    )
    
    print(f"Total announcements fetched: {len(data)}")
    return data

def test_both_limits():
    """Test with both page and announcement limits"""
    print("\n=== Testing Both Limits (2 pages, 30 announcements max) ===")
    
    # Set both limits
    global MAX_PAGES_PER_REQUEST, MAX_ANNOUNCEMENTS_PER_REQUEST
    MAX_PAGES_PER_REQUEST = 2
    MAX_ANNOUNCEMENTS_PER_REQUEST = 30
    
    print("Fetching maximum 2 pages OR 30 announcements (whichever comes first)...")
    data = fetch_announcements(
        category="Result",
        subcategory="",
        company="500325",  # Reliance Industries
        from_date="20250101",
        to_date="20250131",
        announcement_type="C"
    )
    
    print(f"Total announcements fetched: {len(data)}")
    return data

def save_test_results(data, test_name):
    """Save test results to CSV"""
    if not data:
        print(f"No data to save for {test_name}")
        return
    
    # Import pandas
    import pandas as pd
    
    # Process data
    df = process_announcements_data(pd.DataFrame(data))
    
    # Save to CSV
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"pagination_test_{test_name}_{timestamp}.csv"
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    df.to_csv(filepath, index=False)
    print(f"Results saved to: {filepath}")
    
    return filepath

def main():
    """Run pagination tests"""
    print("BSE Scraper Pagination Control Test")
    print("=" * 50)
    
    # Import pandas for data processing
    import pandas as pd
    
    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Run tests
    tests = [
        ("unlimited", test_unlimited_pagination),
        ("limited_pages", test_limited_pages),
        ("limited_announcements", test_limited_announcements),
        ("both_limits", test_both_limits)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            data = test_func()
            results[test_name] = len(data)
            
            # Save results
            save_test_results(data, test_name)
            
        except Exception as e:
            print(f"Error in {test_name}: {e}")
            results[test_name] = 0
    
    # Print summary
    print("\n" + "=" * 50)
    print("PAGINATION TEST SUMMARY")
    print("=" * 50)
    for test_name, count in results.items():
        print(f"{test_name}: {count} announcements")
    
    print("\nCheck the 'output' directory for CSV files with test results.")

if __name__ == "__main__":
    main()
