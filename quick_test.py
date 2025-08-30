#!/usr/bin/env python3
"""
Quick test to demonstrate pagination control
"""

from bse_scraper_enhanced import fetch_announcements, process_announcements_data
from config import *
import pandas as pd
import os

def test_with_limits():
    """Test with specific pagination limits"""
    
    # Set limits for this test
    global MAX_PAGES_PER_REQUEST, MAX_ANNOUNCEMENTS_PER_REQUEST
    MAX_PAGES_PER_REQUEST = 2  # Only 2 pages
    MAX_ANNOUNCEMENTS_PER_REQUEST = 10  # Only 10 announcements
    
    print("=== Testing with Limits ===")
    print(f"Max pages: {MAX_PAGES_PER_REQUEST}")
    print(f"Max announcements: {MAX_ANNOUNCEMENTS_PER_REQUEST}")
    
    # Fetch data
    data = fetch_announcements(
        category="Result",
        subcategory="",
        company="500325",
        from_date="20250101",
        to_date="20250131",
        announcement_type="C"
    )
    
    print(f"\nTotal announcements fetched: {len(data)}")
    
    if data:
        # Process and save
        df = process_announcements_data(pd.DataFrame(data))
        
        # Save to CSV
        filename = "test_with_limits.csv"
        filepath = os.path.join(OUTPUT_DIR, filename)
        df.to_csv(filepath, index=False)
        
        print(f"CSV saved: {filepath}")
        print(f"Columns: {list(df.columns)}")
        
        # Show sample data
        print("\nSample data:")
        print(df[['SLONGNAME', 'NEWS_DT', 'CATEGORYNAME']].head())
    
    return len(data)

if __name__ == "__main__":
    test_with_limits()
