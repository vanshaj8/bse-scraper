import requests
import pandas as pd
import logging
from datetime import datetime
import time
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bse_scraper.log'),
        logging.StreamHandler()
    ]
)

# --------- USER SETTINGS: Update these as needed ---------
ALL_CATEGORIES = ["-1", "AGM/EGM", "Board Meeting", "Company Update", "Corp. Action", "Insider Trading / SAST", "New Listing", "Result", "Integrated Filing", "Others"]
ALL_SUBCATEGORIES = [""]  # Add subcategories if needed, like "Dividend", "Bonus", "Split", etc.
COMPANIES = ["", "500325", "Reliance Industries", "TCS"]  # Company codes or names to filter by (use "" for all)
DATE_RANGES = [("20250801", "20250830"), ("20250101", "20251231")]  # List of (from_date, to_date) tuples
ANNOUNCEMENT_TYPE = ["C"]  # Corporate, can be expanded as per endpoint documentation

# API Configuration
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/115.0.0.0 Safari/537.36",
    "Referer": "https://www.bseindia.com/",
}

url = "https://api.bseindia.com/BseIndiaAPI/api/AnnSubCategoryGetData/w"

def fetch_announcements(category, subcategory, company, from_date, to_date, announcement_type):
    """
    Fetch announcements from BSE API with pagination support.
    
    Args:
        category (str): Announcement category
        subcategory (str): Announcement subcategory
        company (str): Company code or name
        from_date (str): Start date in YYYYMMDD format
        to_date (str): End date in YYYYMMDD format
        announcement_type (str): Type of announcement (C for Corporate)
    
    Returns:
        list: List of announcement data dictionaries
    """
    all_data = []
    payload = {
        "pageno": 1,
        "strCat": category,
        "strPrevDate": from_date,
        "strScrip": company,
        "strSearch": "P",
        "strToDate": to_date,
        "strType": announcement_type,
        "subcategory": subcategory,
    }
    
    try:
        while True:
            logging.info(f"Fetching page {payload['pageno']} for category: {category}, company: {company}, date range: {from_date}-{to_date}")
            
            response = requests.get(url, headers=headers, params=payload, timeout=30)
            response.raise_for_status()
            json_data = response.json()
            
            if "Table" in json_data and json_data["Table"]:
                all_data.extend(json_data["Table"])
                payload["pageno"] += 1
                # Add delay to be respectful to the API
                time.sleep(1)
            else:
                break
                
    except requests.exceptions.RequestException as e:
        logging.error(f"Error fetching data for category {category}, company {company}: {e}")
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
    
    return all_data

def process_announcements_data(df):
    """
    Process and enhance the announcements DataFrame with additional insights.
    
    Args:
        df (pd.DataFrame): Raw announcements data
    
    Returns:
        pd.DataFrame: Processed DataFrame with additional columns
    """
    if df.empty:
        return df
    
    # Add deductions for scenarios: corporate actions, audio/video attachments, etc.
    # Flag Corporate Actions
    df['is_corp_action'] = df['CATEGORYNAME'].str.contains("Corp. Action", case=False, na=False)
    
    # Flag Announcements With File Attachments
    df['has_attachment'] = df['Fld_Attachsize'].fillna(0).astype(int) > 0
    
    # Convert date strings to datetime objects
    df['NEWS_DT'] = pd.to_datetime(df['NEWS_DT'], format='%d/%m/%Y', errors='coerce')
    
    # Add year and month columns for easier analysis
    df['year'] = df['NEWS_DT'].dt.year
    df['month'] = df['NEWS_DT'].dt.month
    
    # Flag important announcements
    df['is_important'] = (
        df['CATEGORYNAME'].str.contains("Result|Board Meeting|Corp. Action", case=False, na=False) |
        df['has_attachment']
    )
    
    return df

def main():
    """Main function to orchestrate the BSE announcements scraping process."""
    logging.info("Starting BSE announcements scraper...")
    
    all_announcements = []
    total_combinations = len(ALL_CATEGORIES) * len(ALL_SUBCATEGORIES) * len(COMPANIES) * len(DATE_RANGES) * len(ANNOUNCEMENT_TYPE)
    current_combination = 0
    
    # Iterate over all combinations of scenarios
    for category in ALL_CATEGORIES:
        for subcategory in ALL_SUBCATEGORIES:
            for company in COMPANIES:
                for from_date, to_date in DATE_RANGES:
                    for announcement_type in ANNOUNCEMENT_TYPE:
                        current_combination += 1
                        logging.info(f"Processing combination {current_combination}/{total_combinations}")
                        
                        data = fetch_announcements(category, subcategory, company, from_date, to_date, announcement_type)
                        if data:
                            all_announcements.extend(data)
                            logging.info(f"Retrieved {len(data)} announcements for this combination")
    
    # Convert to DataFrame
    df = pd.DataFrame(all_announcements)
    
    if not df.empty:
        logging.info(f"Total announcements retrieved: {len(df)}")
        
        # Process the data
        df = process_announcements_data(df)
        
        # Print summary statistics
        print("\n=== BSE ANNOUNCEMENTS SUMMARY ===")
        print(f"Total announcements: {len(df)}")
        print(f"Date range: {df['NEWS_DT'].min()} to {df['NEWS_DT'].max()}")
        print(f"Unique companies: {df['SCRIP_CD'].nunique()}")
        print(f"Corporate actions: {df['is_corp_action'].sum()}")
        print(f"With attachments: {df['has_attachment'].sum()}")
        print(f"Important announcements: {df['is_important'].sum()}")
        
        # Print custom columns
        print("\n=== SAMPLE ANNOUNCEMENTS ===")
        display_columns = ['SLONGNAME', 'SCRIP_CD', 'NEWS_DT', 'CATEGORYNAME', 'NEWSSUB', 'is_corp_action', 'has_attachment']
        print(df[display_columns].head(10))
        
        # Save to CSV
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"bse_announcements_{timestamp}.csv"
        df.to_csv(filename, index=False)
        logging.info(f"Data saved to {filename}")
        
        # Create summary report
        create_summary_report(df, timestamp)
        
    else:
        logging.warning("No data found for any scenario.")
        print("No data found for any scenario.")

def create_summary_report(df, timestamp):
    """Create a summary report of the scraped data."""
    report_filename = f"bse_summary_report_{timestamp}.txt"
    
    with open(report_filename, 'w') as f:
        f.write("BSE ANNOUNCEMENTS SUMMARY REPORT\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total announcements: {len(df)}\n\n")
        
        # Category breakdown
        f.write("ANNOUNCEMENTS BY CATEGORY:\n")
        f.write("-" * 30 + "\n")
        category_counts = df['CATEGORYNAME'].value_counts()
        for category, count in category_counts.items():
            f.write(f"{category}: {count}\n")
        
        f.write(f"\nCorporate actions: {df['is_corp_action'].sum()}\n")
        f.write(f"With attachments: {df['has_attachment'].sum()}\n")
        f.write(f"Important announcements: {df['is_important'].sum()}\n")
    
    logging.info(f"Summary report saved to {report_filename}")

if __name__ == "__main__":
    main()
