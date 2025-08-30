#!/usr/bin/env python3
"""
BSE Announcements CSV Converter - Examples
This script demonstrates various ways to use the CSV converter for different use cases.
"""

from csv_converter import BSECSVConverter
import json
from datetime import datetime, timedelta

def example_basic_conversion():
    """Example 1: Basic CSV conversion with default settings"""
    print("=== Example 1: Basic CSV Conversion ===")
    
    converter = BSECSVConverter()
    
    # Fetch and convert with default settings
    filepath = converter.fetch_and_convert(
        category="Result",
        company="500325",  # Reliance Industries
        from_date="20250101",
        to_date="20250131",
        output_format="detailed"
    )
    
    if filepath:
        print(f"✓ Basic conversion completed: {filepath}")
    else:
        print("✗ No data found for basic conversion")
    
    print()

def example_custom_columns():
    """Example 2: Custom column selection"""
    print("=== Example 2: Custom Column Selection ===")
    
    converter = BSECSVConverter()
    
    # Define custom columns
    custom_columns = [
        'SLONGNAME', 'SCRIP_CD', 'NEWS_DT', 'CATEGORYNAME', 
        'is_corp_action', 'has_attachment'
    ]
    
    filepath = converter.fetch_and_convert(
        category="Corp. Action",
        from_date="20250101",
        to_date="20250131",
        output_format="custom",
        custom_columns=custom_columns,
        filename_prefix="corporate_actions_custom"
    )
    
    if filepath:
        print(f"✓ Custom columns conversion completed: {filepath}")
    else:
        print("✗ No data found for custom columns conversion")
    
    print()

def example_filtered_conversion():
    """Example 3: Filtered conversion - only important announcements"""
    print("=== Example 3: Filtered Conversion ===")
    
    converter = BSECSVConverter()
    
    filepath = converter.fetch_and_convert(
        category="-1",  # All categories
        from_date="20250101",
        to_date="20250131",
        output_format="detailed",
        filter_important=True,
        sort_by="NEWS_DT",
        filename_prefix="important_announcements"
    )
    
    if filepath:
        print(f"✓ Filtered conversion completed: {filepath}")
    else:
        print("✗ No data found for filtered conversion")
    
    print()

def example_attachments_only():
    """Example 4: Only announcements with attachments"""
    print("=== Example 4: Attachments Only ===")
    
    converter = BSECSVConverter()
    
    filepath = converter.fetch_and_convert(
        category="-1",
        from_date="20250101",
        to_date="20250131",
        output_format="full",
        filter_attachments=True,
        sort_by="Fld_Attachsize",
        filename_prefix="announcements_with_attachments"
    )
    
    if filepath:
        print(f"✓ Attachments conversion completed: {filepath}")
    else:
        print("✗ No data found for attachments conversion")
    
    print()

def example_multiple_companies():
    """Example 5: Multiple companies comparison"""
    print("=== Example 5: Multiple Companies Comparison ===")
    
    converter = BSECSVConverter()
    
    companies = ["500325", "532540", "500209"]  # Reliance, TCS, Infosys
    all_data = []
    
    for company in companies:
        print(f"Fetching data for company: {company}")
        data = converter.fetch_and_convert(
            category="Result",
            company=company,
            from_date="20250101",
            to_date="20250131",
            output_format="basic",
            filename_prefix=f"results_{company}"
        )
        if data:
            all_data.append(data)
    
    if all_data:
        print(f"✓ Multiple companies conversion completed: {len(all_data)} files")
    else:
        print("✗ No data found for multiple companies")
    
    print()

def example_date_formats():
    """Example 6: Different date formats"""
    print("=== Example 6: Different Date Formats ===")
    
    converter = BSECSVConverter()
    
    # Different date formats
    date_formats = [
        ("%Y-%m-%d", "ISO"),
        ("%d/%m/%Y", "DD/MM/YYYY"),
        ("%m/%d/%Y", "MM/DD/YYYY"),
        ("%Y%m%d", "YYYYMMDD")
    ]
    
    for date_format, format_name in date_formats:
        print(f"Creating CSV with {format_name} date format...")
        filepath = converter.fetch_and_convert(
            category="Board Meeting",
            from_date="20250101",
            to_date="20250131",
            output_format="detailed",
            date_format=date_format,
            filename_prefix=f"board_meetings_{format_name.lower()}"
        )
        if filepath:
            print(f"✓ {format_name} format completed: {filepath}")
    
    print()

def example_excel_export():
    """Example 7: CSV to Excel conversion"""
    print("=== Example 7: Excel Export ===")
    
    converter = BSECSVConverter()
    
    # First create CSV
    csv_filepath = converter.fetch_and_convert(
        category="Corp. Action",
        from_date="20250101",
        to_date="20250131",
        output_format="detailed",
        filename_prefix="corporate_actions_excel"
    )
    
    if csv_filepath:
        # Convert to Excel
        excel_filepath = converter.export_to_excel(csv_filepath)
        if excel_filepath:
            print(f"✓ Excel export completed: {excel_filepath}")
        else:
            print("✗ Excel export failed")
    else:
        print("✗ No CSV file created for Excel export")
    
    print()

def example_existing_data():
    """Example 8: Convert existing data"""
    print("=== Example 8: Convert Existing Data ===")
    
    converter = BSECSVConverter()
    
    # Sample existing data
    existing_data = [
        {
            "SLONGNAME": "Sample Company 1",
            "SCRIP_CD": "123456",
            "NEWS_DT": "15/01/2025",
            "CATEGORYNAME": "Result",
            "NEWSSUB": "Q3 Results",
            "Fld_Attachsize": "1024",
            "ATTACHMENTNAME": "results.pdf"
        },
        {
            "SLONGNAME": "Sample Company 2",
            "SCRIP_CD": "789012",
            "NEWS_DT": "16/01/2025",
            "CATEGORYNAME": "Board Meeting",
            "NEWSSUB": "Board Meeting Notice",
            "Fld_Attachsize": "0",
            "ATTACHMENTNAME": ""
        }
    ]
    
    filepath = converter.convert_existing_data(
        data=existing_data,
        output_format="detailed",
        sort_by="NEWS_DT",
        filename="existing_data_sample.csv"
    )
    
    if filepath:
        print(f"✓ Existing data conversion completed: {filepath}")
    else:
        print("✗ Existing data conversion failed")
    
    print()

def example_batch_processing():
    """Example 9: Batch processing multiple categories"""
    print("=== Example 9: Batch Processing ===")
    
    converter = BSECSVConverter()
    
    categories = ["Result", "Board Meeting", "Corp. Action"]
    results = []
    
    for category in categories:
        print(f"Processing category: {category}")
        filepath = converter.fetch_and_convert(
            category=category,
            from_date="20250101",
            to_date="20250131",
            output_format="detailed",
            filename_prefix=f"batch_{category.lower().replace(' ', '_')}"
        )
        if filepath:
            results.append((category, filepath))
    
    print(f"✓ Batch processing completed: {len(results)} files")
    for category, filepath in results:
        print(f"  - {category}: {filepath}")
    
    print()

def example_available_columns():
    """Example 10: List available columns"""
    print("=== Example 10: Available Columns ===")
    
    converter = BSECSVConverter()
    columns = converter.get_available_columns()
    
    print("Available columns for CSV export:")
    for i, col in enumerate(columns, 1):
        print(f"  {i:2d}. {col}")
    
    print()

def main():
    """Run all examples"""
    print("BSE Announcements CSV Converter - Examples")
    print("=" * 50)
    
    examples = [
        ("Basic Conversion", example_basic_conversion),
        ("Custom Columns", example_custom_columns),
        ("Filtered Conversion", example_filtered_conversion),
        ("Attachments Only", example_attachments_only),
        ("Multiple Companies", example_multiple_companies),
        ("Date Formats", example_date_formats),
        ("Excel Export", example_excel_export),
        ("Existing Data", example_existing_data),
        ("Batch Processing", example_batch_processing),
        ("Available Columns", example_available_columns)
    ]
    
    for name, func in examples:
        try:
            func()
        except Exception as e:
            print(f"Error in {name}: {e}")
            print("Continuing with next example...")
    
    print("=" * 50)
    print("All examples completed!")
    print("\nCheck the 'output' directory for generated CSV files.")


if __name__ == "__main__":
    main()
