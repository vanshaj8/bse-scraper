#!/usr/bin/env python3
"""
Example usage of the BSE Announcements Scraper
This script demonstrates how to use the scraper for specific use cases.
"""

import pandas as pd
from datetime import datetime
from bse_scraper_enhanced import fetch_announcements, process_announcements_data

def fetch_quarterly_results():
    """Example: Fetch quarterly results for specific companies."""
    print("Fetching quarterly results...")
    
    # Focus on results category for specific companies
    companies = ["500325", "TCS"]  # Reliance Industries and TCS
    date_range = ("20250101", "20250331")  # Q1 2025
    
    all_results = []
    
    for company in companies:
        print(f"Fetching results for company: {company}")
        data = fetch_announcements(
            category="Result",
            subcategory="",
            company=company,
            from_date=date_range[0],
            to_date=date_range[1],
            announcement_type="C"
        )
        all_results.extend(data)
    
    if all_results:
        df = pd.DataFrame(all_results)
        df = process_announcements_data(df)
        
        print(f"\nFound {len(df)} quarterly result announcements")
        print("\nSample results:")
        print(df[['SLONGNAME', 'NEWS_DT', 'NEWSSUB']].head())
        
        # Save to CSV
        filename = f"quarterly_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df.to_csv(filename, index=False)
        print(f"\nResults saved to: {filename}")
    else:
        print("No quarterly results found for the specified period.")

def fetch_board_meetings():
    """Example: Fetch board meeting announcements."""
    print("\nFetching board meeting announcements...")
    
    # Fetch board meetings for all companies in a specific period
    data = fetch_announcements(
        category="Board Meeting",
        subcategory="",
        company="",  # All companies
        from_date="20250101",
        to_date="20250131",
        announcement_type="C"
    )
    
    if data:
        df = pd.DataFrame(data)
        df = process_announcements_data(df)
        
        print(f"\nFound {len(df)} board meeting announcements")
        print("\nSample board meetings:")
        print(df[['SLONGNAME', 'NEWS_DT', 'NEWSSUB']].head())
        
        # Filter for important board meetings (with attachments)
        important_meetings = df[df['has_attachment'] == True]
        print(f"\nImportant board meetings (with attachments): {len(important_meetings)}")
        
        # Save to CSV
        filename = f"board_meetings_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df.to_csv(filename, index=False)
        print(f"\nBoard meetings saved to: {filename}")
    else:
        print("No board meeting announcements found for the specified period.")

def fetch_corporate_actions():
    """Example: Fetch corporate actions like dividends, bonuses, splits."""
    print("\nFetching corporate actions...")
    
    data = fetch_announcements(
        category="Corp. Action",
        subcategory="",
        company="",
        from_date="20250101",
        to_date="20250131",
        announcement_type="C"
    )
    
    if data:
        df = pd.DataFrame(data)
        df = process_announcements_data(df)
        
        print(f"\nFound {len(df)} corporate action announcements")
        print("\nSample corporate actions:")
        print(df[['SLONGNAME', 'NEWS_DT', 'NEWSSUB']].head())
        
        # Analyze by subcategory if available
        if 'SUBCATEGORY' in df.columns:
            print("\nCorporate actions by type:")
            print(df['SUBCATEGORY'].value_counts())
        
        # Save to CSV
        filename = f"corporate_actions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df.to_csv(filename, index=False)
        print(f"\nCorporate actions saved to: {filename}")
    else:
        print("No corporate action announcements found for the specified period.")

def analyze_announcement_trends():
    """Example: Analyze announcement trends over time."""
    print("\nAnalyzing announcement trends...")
    
    # Fetch all announcements for a longer period
    data = fetch_announcements(
        category="-1",  # All categories
        subcategory="",
        company="",
        from_date="20250101",
        to_date="20250131",
        announcement_type="C"
    )
    
    if data:
        df = pd.DataFrame(data)
        df = process_announcements_data(df)
        
        print(f"\nTotal announcements: {len(df)}")
        
        # Analyze by category
        print("\nAnnouncements by category:")
        category_counts = df['CATEGORYNAME'].value_counts()
        for category, count in category_counts.items():
            print(f"  {category}: {count}")
        
        # Analyze by company (top 10)
        print("\nTop 10 companies by announcement count:")
        company_counts = df['SLONGNAME'].value_counts().head(10)
        for company, count in company_counts.items():
            print(f"  {company}: {count}")
        
        # Analyze by date (if date processing worked)
        if 'year' in df.columns and 'month' in df.columns:
            print("\nAnnouncements by month:")
            monthly_counts = df.groupby(['year', 'month']).size()
            for (year, month), count in monthly_counts.items():
                print(f"  {year}-{month:02d}: {count}")
        
        # Save analysis
        filename = f"announcement_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df.to_csv(filename, index=False)
        print(f"\nAnalysis saved to: {filename}")
    else:
        print("No announcements found for trend analysis.")

def main():
    """Run example use cases."""
    print("BSE Announcements Scraper - Example Usage")
    print("=" * 50)
    
    # Run different examples
    examples = [
        ("Quarterly Results", fetch_quarterly_results),
        ("Board Meetings", fetch_board_meetings),
        ("Corporate Actions", fetch_corporate_actions),
        ("Trend Analysis", analyze_announcement_trends)
    ]
    
    for name, func in examples:
        try:
            print(f"\n{'='*20} {name} {'='*20}")
            func()
        except Exception as e:
            print(f"Error in {name}: {e}")
            print("Continuing with next example...")
    
    print("\n" + "=" * 50)
    print("Example usage completed!")
    print("\nCheck the generated CSV files for the results.")

if __name__ == "__main__":
    main()
