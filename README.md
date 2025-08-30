# BSE Announcements Scraper

A Python-based tool to scrape and analyze announcements from the Bombay Stock Exchange (BSE) API. This tool fetches corporate announcements, processes them, and provides insights with detailed reporting.

## Features

- **Comprehensive Data Collection**: Fetches announcements across multiple categories, companies, and date ranges
- **Smart Filtering**: Filter by announcement categories, companies, date ranges, and announcement types
- **Data Processing**: Automatically flags corporate actions, attachments, and important announcements
- **Detailed Reporting**: Generates both CSV exports and summary reports
- **Logging**: Comprehensive logging for debugging and monitoring
- **Rate Limiting**: Built-in delays to respect API limits
- **Error Handling**: Robust error handling for network issues and API failures

## Installation

1. **Clone or download the project files**

2. **Install required dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

Edit the `config.py` file to customize your scraping parameters:

### Key Settings

- **Categories**: Choose from available BSE announcement categories
- **Companies**: Filter by specific company codes or names (use `""` for all companies)
- **Date Ranges**: Specify date ranges in YYYYMMDD format
- **Output Directory**: Where to save CSV files and reports
- **Request Settings**: Timeout and delay settings for API calls

### Example Configuration

```python
# Filter for specific companies and date range
COMPANIES = ["500325", "TCS"]  # Reliance Industries and TCS
DATE_RANGES = [("20250101", "20250131")]  # January 2025 only

# Focus on important categories
ALL_CATEGORIES = ["Result", "Board Meeting", "Corp. Action"]
```

## Usage

### Basic Usage

Run the enhanced scraper (recommended):
```bash
python bse_scraper_enhanced.py
```

Or run the original script:
```bash
python bse_announcements_scraper.py
```

### Output Files

The scraper generates several output files:

1. **CSV File**: `output/bse_announcements_YYYYMMDD_HHMMSS.csv`
   - Contains all scraped announcements with processed columns
   - Includes flags for corporate actions, attachments, and importance

2. **Summary Report**: `output/bse_summary_report_YYYYMMDD_HHMMSS.txt`
   - Overview of scraped data
   - Category breakdown
   - Top companies by announcement count

3. **Log File**: `output/bse_scraper.log`
   - Detailed execution log
   - Error messages and debugging information

### Data Columns

The CSV output includes the following columns:

- **Basic Info**: `SLONGNAME`, `SCRIP_CD`, `NEWS_DT`, `CATEGORYNAME`, `NEWSSUB`
- **Processed Flags**: `is_corp_action`, `has_attachment`, `is_important`
- **Date Analysis**: `year`, `month`
- **Original Data**: All fields from the BSE API response

## Advanced Usage

### CSV Conversion

The project includes a dedicated CSV converter with multiple options:

```bash
# Basic CSV conversion
python csv_converter.py

# Convert with custom columns
python csv_converter.py --format custom --columns "SLONGNAME,SCRIP_CD,NEWS_DT"

# Filter important announcements only
python csv_converter.py --filter-important --sort-by "NEWS_DT"

# Export to Excel format
python csv_converter.py --excel

# List available columns
python csv_converter.py --list-columns

# Create sample CSV
python csv_converter.py --sample
```

### CSV Output Formats

- **Basic**: Essential columns (Company, Code, Date, Category, Subject)
- **Detailed**: Basic + processed flags (Corporate Action, Attachments, Important)
- **Full**: All available columns including attachment details
- **Custom**: User-defined column selection

### CSV Converter Features

- Multiple output formats (basic, detailed, full, custom)
- Filter and sort data before conversion
- Custom column selection
- Date formatting options
- Export to Excel format
- Batch processing capabilities
- Data validation and cleaning

### Custom Analysis

You can import the scraper functions for custom analysis:

```python
from bse_scraper_enhanced import fetch_announcements, process_announcements_data
from csv_converter import BSECSVConverter
import pandas as pd

# Fetch specific data
data = fetch_announcements("Result", "", "500325", "20250101", "20250131", "C")
df = pd.DataFrame(data)
df = process_announcements_data(df)

# Convert to CSV with custom settings
converter = BSECSVConverter()
filepath = converter.convert_existing_data(
    data=data,
    output_format="detailed",
    filter_important=True,
    sort_by="NEWS_DT"
)

# Custom analysis
important_announcements = df[df['is_important'] == True]
print(f"Found {len(important_announcements)} important announcements")
```

### Batch Processing

For large-scale data collection, consider:

1. **Breaking down date ranges** into smaller chunks
2. **Processing companies individually** to avoid timeouts
3. **Using different categories** in separate runs

### CSV Examples

Run the example script to see various CSV conversion scenarios:

```bash
python csv_examples.py
```

This will demonstrate:
- Basic CSV conversion
- Custom column selection
- Filtered conversions
- Multiple date formats
- Excel export
- Batch processing
- And more...

## Troubleshooting

### Common Issues

1. **No data returned**: Check if the date range is valid and contains announcements
2. **API errors**: Verify the API endpoint is accessible and headers are correct
3. **Rate limiting**: Increase `REQUEST_DELAY` in config.py if getting blocked
4. **Memory issues**: Process smaller date ranges for large datasets

### Debug Mode

Enable debug logging by changing `LOG_LEVEL = "DEBUG"` in `config.py`.

## API Information

This scraper uses the BSE India API endpoint:
- **URL**: `https://api.bseindia.com/BseIndiaAPI/api/AnnSubCategoryGetData/w`
- **Method**: GET
- **Parameters**: Category, date range, company, announcement type

## Legal and Ethical Considerations

- **Respect Rate Limits**: The scraper includes built-in delays to avoid overwhelming the API
- **Terms of Service**: Ensure compliance with BSE's terms of service
- **Data Usage**: Use scraped data responsibly and in accordance with applicable regulations
- **Attribution**: Consider providing attribution when using BSE data

## Contributing

Feel free to contribute improvements:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is provided as-is for educational and research purposes. Please ensure compliance with BSE's terms of service and applicable laws when using this tool.

## Testing

The project includes comprehensive test cases to verify functionality:

### Running Tests

1. **Run all tests**:
   ```bash
   python test_cases.py
   ```

2. **Use the test runner for specific categories**:
   ```bash
   python run_tests.py --list                    # List all available tests
   python run_tests.py --unit                    # Run unit tests only
   python run_tests.py --integration             # Run integration tests only
   python run_tests.py --data                    # Run data processing tests only
   python run_tests.py --config                  # Run configuration tests only
   python run_tests.py --error                   # Run error handling tests only
   python run_tests.py --performance             # Run performance tests only
   python run_tests.py --quick                   # Run quick tests (skip performance)
   python run_tests.py --verbose                 # Run with verbose output
   ```

### Test Categories

- **Unit Tests**: Test individual functions and data processing
- **Integration Tests**: Test API connectivity and data flow
- **Data Processing Tests**: Test data transformation and analysis
- **Configuration Tests**: Test configuration loading and validation
- **Error Handling Tests**: Test error scenarios and edge cases
- **Performance Tests**: Test with larger datasets

### Test Coverage

The test suite covers:
- Data processing and transformation
- API integration (mocked)
- Error handling and edge cases
- Configuration validation
- File I/O operations
- Performance with large datasets

## Support

For issues or questions:
1. Check the log files for error details
2. Review the configuration settings
3. Test with smaller date ranges first
4. Ensure all dependencies are installed correctly
5. Run the test suite to verify functionality
