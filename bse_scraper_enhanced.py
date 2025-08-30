import requests
import pandas as pd
import logging
from datetime import datetime
import time
import os
from config import *

# Create output directory if it doesn't exist
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(OUTPUT_DIR, 'bse_scraper.log')),
        logging.StreamHandler()
    ]
)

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
            
            # Check page limit
            if MAX_PAGES_PER_REQUEST > 0 and payload['pageno'] > MAX_PAGES_PER_REQUEST:
                logging.info(f"Reached maximum pages limit ({MAX_PAGES_PER_REQUEST}) for {category}, {company}")
                break
            
            # Check announcements limit
            if MAX_ANNOUNCEMENTS_PER_REQUEST > 0 and len(all_data) >= MAX_ANNOUNCEMENTS_PER_REQUEST:
                logging.info(f"Reached maximum announcements limit ({MAX_ANNOUNCEMENTS_PER_REQUEST}) for {category}, {company}")
                break
            
            response = requests.get(API_URL, headers=API_HEADERS, params=payload, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            json_data = response.json()
            
            if "Table" in json_data and json_data["Table"]:
                all_data.extend(json_data["Table"])
                payload["pageno"] += 1
                # Add delay to be respectful to the API
                time.sleep(REQUEST_DELAY)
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
    important_pattern = "|".join(IMPORTANT_CATEGORIES)
    df['is_important'] = (
        df['CATEGORYNAME'].str.contains(important_pattern, case=False, na=False) |
        df['has_attachment']
    )
    
    return df

def save_data(df, timestamp):
    """Save data to CSV and create summary report."""
    # Save to CSV
    csv_filename = os.path.join(OUTPUT_DIR, f"bse_announcements_{timestamp}.csv")
    df.to_csv(csv_filename, index=False)
    logging.info(f"Data saved to {csv_filename}")
    
    # Create summary report
    report_filename = os.path.join(OUTPUT_DIR, f"bse_summary_report_{timestamp}.txt")
    create_summary_report(df, report_filename)
    
    return csv_filename, report_filename

def create_summary_report(df, report_filename):
    """Create a summary report of the scraped data."""
    with open(report_filename, 'w') as f:
        f.write("BSE ANNOUNCEMENTS SUMMARY REPORT\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total announcements: {len(df)}\n\n")
        
        # Date range
        if not df.empty and 'NEWS_DT' in df.columns:
            f.write(f"Date range: {df['NEWS_DT'].min()} to {df['NEWS_DT'].max()}\n")
            f.write(f"Unique companies: {df['SCRIP_CD'].nunique()}\n\n")
        
        # Category breakdown
        f.write("ANNOUNCEMENTS BY CATEGORY:\n")
        f.write("-" * 30 + "\n")
        category_counts = df['CATEGORYNAME'].value_counts()
        for category, count in category_counts.items():
            f.write(f"{category}: {count}\n")
        
        f.write(f"\nCorporate actions: {df['is_corp_action'].sum()}\n")
        f.write(f"With attachments: {df['has_attachment'].sum()}\n")
        f.write(f"Important announcements: {df['is_important'].sum()}\n")
        
        # Top companies by announcement count
        f.write(f"\nTOP 10 COMPANIES BY ANNOUNCEMENT COUNT:\n")
        f.write("-" * 40 + "\n")
        company_counts = df['SLONGNAME'].value_counts().head(10)
        for company, count in company_counts.items():
            f.write(f"{company}: {count}\n")
    
    logging.info(f"Summary report saved to {report_filename}")

def print_summary(df):
    """Print a summary of the scraped data to console."""
    if df.empty:
        print("No data found for any scenario.")
        return
    
    print("\n=== BSE ANNOUNCEMENTS SUMMARY ===")
    print(f"Total announcements: {len(df)}")
    if 'NEWS_DT' in df.columns:
        print(f"Date range: {df['NEWS_DT'].min()} to {df['NEWS_DT'].max()}")
        print(f"Unique companies: {df['SCRIP_CD'].nunique()}")
    print(f"Corporate actions: {df['is_corp_action'].sum()}")
    print(f"With attachments: {df['has_attachment'].sum()}")
    print(f"Important announcements: {df['is_important'].sum()}")
    
    # Print sample announcements
    print("\n=== SAMPLE ANNOUNCEMENTS ===")
    display_columns = ['SLONGNAME', 'SCRIP_CD', 'NEWS_DT', 'CATEGORYNAME', 'NEWSSUB', 'is_corp_action', 'has_attachment']
    available_columns = [col for col in display_columns if col in df.columns]
    print(df[available_columns].head(10))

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
        
        # Print summary
        print_summary(df)
        
        # Save data
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        csv_file, report_file = save_data(df, timestamp)
        
        print(f"\nFiles saved:")
        print(f"CSV: {csv_file}")
        print(f"Report: {report_file}")
        
    else:
        logging.warning("No data found for any scenario.")
        print("No data found for any scenario.")

if __name__ == "__main__":
    main()
