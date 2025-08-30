# BSE Announcements Scraper Configuration
# Update these settings as needed for your specific requirements

# API Configuration
API_URL = "https://api.bseindia.com/BseIndiaAPI/api/AnnSubCategoryGetData/w"
API_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/115.0.0.0 Safari/537.36",
    "Referer": "https://www.bseindia.com/",
}

# Request Settings
REQUEST_TIMEOUT = 30  # seconds
REQUEST_DELAY = 1     # seconds between requests

# Pagination Control Settings
MAX_PAGES_PER_REQUEST = 0  # 0 = unlimited, set to a number to limit pages
MAX_ANNOUNCEMENTS_PER_REQUEST = 0  # 0 = unlimited, set to a number to limit total announcements

# Data Filtering Settings
ALL_CATEGORIES = [
    "-1",                    # All categories
    "AGM/EGM",              # Annual General Meeting / Extraordinary General Meeting
    "Board Meeting",         # Board meetings
    "Company Update",        # Company updates
    "Corp. Action",         # Corporate actions
    "Insider Trading / SAST", # Insider trading
    "New Listing",          # New listings
    "Result",               # Results
    "Integrated Filing",    # Integrated filings
    "Others"                # Other announcements
]

ALL_SUBCATEGORIES = [""]  # Add subcategories if needed, like "Dividend", "Bonus", "Split", etc.

# Company filters - use "" for all companies, or specific company codes/names
COMPANIES = [
    "",                    # All companies
    "500325",             # Reliance Industries (example)
    "Reliance Industries", # Company name
    "TCS"                 # TCS (example)
]

# Date ranges in YYYYMMDD format
DATE_RANGES = [
    ("20250801", "20250830"),  # August 2025
    ("20250101", "20251231"),  # Full year 2025
]

# Announcement types
ANNOUNCEMENT_TYPE = ["C"]  # C = Corporate, can be expanded as per endpoint documentation

# Output Settings
OUTPUT_DIR = "output"  # Directory to save output files
LOG_LEVEL = "INFO"     # Logging level: DEBUG, INFO, WARNING, ERROR

# Data Processing Settings
IMPORTANT_CATEGORIES = ["Result", "Board Meeting", "Corp. Action"]  # Categories marked as important
