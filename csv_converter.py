#!/usr/bin/env python3
"""
BSE Announcements CSV Converter
This script converts BSE announcement data to CSV format with various options and customizations.

Features:
- Convert raw API data to CSV
- Multiple output formats (basic, detailed, custom)
- Filter and sort data before conversion
- Custom column selection
- Date formatting options
- Export to different file formats
- Data validation and cleaning
"""

import pandas as pd
import os
import sys
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import argparse
import json

# Import scraper functions
try:
    from bse_scraper_enhanced import fetch_announcements, process_announcements_data
    from config import *
except ImportError as e:
    print(f"Error importing scraper modules: {e}")
    print("Make sure all files are in the same directory")
    sys.exit(1)


class BSECSVConverter:
    """Class to handle BSE announcement data conversion to CSV"""
    
    def __init__(self, output_dir: str = "output"):
        """
        Initialize the CSV converter
        
        Args:
            output_dir (str): Directory to save CSV files
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # Define standard column mappings
        self.column_mappings = {
            'basic': [
                'SLONGNAME', 'SCRIP_CD', 'NEWS_DT', 'CATEGORYNAME', 'NEWSSUB'
            ],
            'detailed': [
                'SLONGNAME', 'SCRIP_CD', 'NEWS_DT', 'CATEGORYNAME', 'NEWSSUB',
                'is_corp_action', 'has_attachment', 'is_important', 'year', 'month'
            ],
            'full': [
                'SLONGNAME', 'SCRIP_CD', 'NEWS_DT', 'CATEGORYNAME', 'NEWSSUB',
                'Fld_Attachsize', 'ATTACHMENTNAME', 'is_corp_action', 'has_attachment',
                'is_important', 'year', 'month'
            ]
        }
    
    def fetch_and_convert(self, 
                         category: str = "-1",
                         subcategory: str = "",
                         company: str = "",
                         from_date: str = "",
                         to_date: str = "",
                         announcement_type: str = "C",
                         output_format: str = "detailed",
                         custom_columns: Optional[List[str]] = None,
                         sort_by: Optional[str] = None,
                         filter_important: bool = False,
                         filter_attachments: bool = False,
                         date_format: str = "%Y-%m-%d",
                         filename_prefix: str = "bse_announcements") -> str:
        """
        Fetch data and convert to CSV
        
        Args:
            category (str): Announcement category
            subcategory (str): Announcement subcategory
            company (str): Company code or name
            from_date (str): Start date in YYYYMMDD format
            to_date (str): End date in YYYYMMDD format
            announcement_type (str): Type of announcement
            output_format (str): CSV format ('basic', 'detailed', 'full', 'custom')
            custom_columns (List[str]): Custom columns for 'custom' format
            sort_by (str): Column to sort by
            filter_important (bool): Filter only important announcements
            filter_attachments (bool): Filter only announcements with attachments
            date_format (str): Date format for output
            filename_prefix (str): Prefix for output filename
            
        Returns:
            str: Path to the generated CSV file
        """
        print(f"Fetching announcements for category: {category}, company: {company}")
        
        # Fetch data
        raw_data = fetch_announcements(
            category=category,
            subcategory=subcategory,
            company=company,
            from_date=from_date,
            to_date=to_date,
            announcement_type=announcement_type
        )
        
        if not raw_data:
            print("No data found for the specified criteria")
            return None
        
        # Convert to DataFrame and process
        df = pd.DataFrame(raw_data)
        df = process_announcements_data(df)
        
        # Apply filters
        df = self._apply_filters(df, filter_important, filter_attachments)
        
        # Select columns based on format
        df = self._select_columns(df, output_format, custom_columns)
        
        # Sort data
        if sort_by and sort_by in df.columns:
            df = df.sort_values(by=sort_by, ascending=False)
        
        # Format dates
        df = self._format_dates(df, date_format)
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{filename_prefix}_{timestamp}.csv"
        filepath = os.path.join(self.output_dir, filename)
        
        # Save to CSV
        df.to_csv(filepath, index=False, encoding='utf-8')
        
        print(f"CSV file saved: {filepath}")
        print(f"Records exported: {len(df)}")
        
        return filepath
    
    def convert_existing_data(self, 
                            data: List[Dict],
                            output_format: str = "detailed",
                            custom_columns: Optional[List[str]] = None,
                            sort_by: Optional[str] = None,
                            filter_important: bool = False,
                            filter_attachments: bool = False,
                            date_format: str = "%Y-%m-%d",
                            filename: str = "bse_data.csv") -> str:
        """
        Convert existing data to CSV
        
        Args:
            data (List[Dict]): List of announcement dictionaries
            output_format (str): CSV format
            custom_columns (List[str]): Custom columns for 'custom' format
            sort_by (str): Column to sort by
            filter_important (bool): Filter only important announcements
            filter_attachments (bool): Filter only announcements with attachments
            date_format (str): Date format for output
            filename (str): Output filename
            
        Returns:
            str: Path to the generated CSV file
        """
        if not data:
            print("No data provided for conversion")
            return None
        
        # Convert to DataFrame and process
        df = pd.DataFrame(data)
        df = process_announcements_data(df)
        
        # Apply filters
        df = self._apply_filters(df, filter_important, filter_attachments)
        
        # Select columns based on format
        df = self._select_columns(df, output_format, custom_columns)
        
        # Sort data
        if sort_by and sort_by in df.columns:
            df = df.sort_values(by=sort_by, ascending=False)
        
        # Format dates
        df = self._format_dates(df, date_format)
        
        # Save to CSV
        filepath = os.path.join(self.output_dir, filename)
        df.to_csv(filepath, index=False, encoding='utf-8')
        
        print(f"CSV file saved: {filepath}")
        print(f"Records exported: {len(df)}")
        
        return filepath
    
    def _apply_filters(self, df: pd.DataFrame, filter_important: bool, filter_attachments: bool) -> pd.DataFrame:
        """Apply filters to the DataFrame"""
        if filter_important:
            df = df[df['is_important'] == True]
            print(f"Filtered to important announcements: {len(df)} records")
        
        if filter_attachments:
            df = df[df['has_attachment'] == True]
            print(f"Filtered to announcements with attachments: {len(df)} records")
        
        return df
    
    def _select_columns(self, df: pd.DataFrame, output_format: str, custom_columns: Optional[List[str]] = None) -> pd.DataFrame:
        """Select columns based on output format"""
        if output_format == 'custom' and custom_columns:
            # Use custom columns
            available_columns = [col for col in custom_columns if col in df.columns]
            missing_columns = [col for col in custom_columns if col not in df.columns]
            if missing_columns:
                print(f"Warning: Columns not found: {missing_columns}")
            return df[available_columns]
        elif output_format in self.column_mappings:
            # Use predefined column mapping
            columns = self.column_mappings[output_format]
            available_columns = [col for col in columns if col in df.columns]
            return df[available_columns]
        else:
            # Return all columns
            return df
    
    def _format_dates(self, df: pd.DataFrame, date_format: str) -> pd.DataFrame:
        """Format date columns"""
        if 'NEWS_DT' in df.columns:
            try:
                # Convert to datetime and format
                df['NEWS_DT'] = pd.to_datetime(df['NEWS_DT'], format='%d/%m/%Y', errors='coerce')
                df['NEWS_DT'] = df['NEWS_DT'].dt.strftime(date_format)
            except Exception as e:
                print(f"Warning: Could not format dates: {e}")
        
        return df
    
    def get_available_columns(self) -> List[str]:
        """Get list of available columns from sample data"""
        sample_data = [
            {
                "SLONGNAME": "Sample Company",
                "SCRIP_CD": "123456",
                "NEWS_DT": "15/01/2025",
                "CATEGORYNAME": "Result",
                "NEWSSUB": "Sample Announcement",
                "Fld_Attachsize": "1024",
                "ATTACHMENTNAME": "sample.pdf"
            }
        ]
        
        df = pd.DataFrame(sample_data)
        df = process_announcements_data(df)
        return list(df.columns)
    
    def export_to_excel(self, csv_filepath: str, excel_filename: str = None) -> str:
        """Convert CSV to Excel format"""
        if not os.path.exists(csv_filepath):
            print(f"CSV file not found: {csv_filepath}")
            return None
        
        # Read CSV
        df = pd.read_csv(csv_filepath)
        
        # Generate Excel filename
        if not excel_filename:
            base_name = os.path.splitext(os.path.basename(csv_filepath))[0]
            excel_filename = f"{base_name}.xlsx"
        
        excel_filepath = os.path.join(self.output_dir, excel_filename)
        
        # Save to Excel
        with pd.ExcelWriter(excel_filepath, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Announcements', index=False)
            
            # Add summary sheet
            summary_data = {
                'Metric': ['Total Announcements', 'Corporate Actions', 'With Attachments', 'Important'],
                'Count': [
                    len(df),
                    df.get('is_corp_action', pd.Series()).sum(),
                    df.get('has_attachment', pd.Series()).sum(),
                    df.get('is_important', pd.Series()).sum()
                ]
            }
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
        
        print(f"Excel file saved: {excel_filepath}")
        return excel_filepath


def create_sample_csv():
    """Create a sample CSV file for demonstration"""
    converter = BSECSVConverter()
    
    # Sample data
    sample_data = [
        {
            "SLONGNAME": "Reliance Industries Limited",
            "SCRIP_CD": "500325",
            "NEWS_DT": "15/01/2025",
            "CATEGORYNAME": "Result",
            "NEWSSUB": "Quarterly Results",
            "Fld_Attachsize": "1024",
            "ATTACHMENTNAME": "results.pdf"
        },
        {
            "SLONGNAME": "TCS Limited",
            "SCRIP_CD": "532540",
            "NEWS_DT": "16/01/2025",
            "CATEGORYNAME": "Board Meeting",
            "NEWSSUB": "Board Meeting Notice",
            "Fld_Attachsize": "0",
            "ATTACHMENTNAME": ""
        },
        {
            "SLONGNAME": "Infosys Limited",
            "SCRIP_CD": "500209",
            "NEWS_DT": "17/01/2025",
            "CATEGORYNAME": "Corp. Action",
            "NEWSSUB": "Dividend Declaration",
            "Fld_Attachsize": "2048",
            "ATTACHMENTNAME": "dividend.pdf"
        }
    ]
    
    # Convert to CSV
    filepath = converter.convert_existing_data(
        data=sample_data,
        output_format="detailed",
        filename="sample_announcements.csv"
    )
    
    return filepath


def main():
    """Main function to handle command line arguments"""
    parser = argparse.ArgumentParser(
        description="BSE Announcements CSV Converter",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Convert with default settings
  python csv_converter.py

  # Convert specific category and company
  python csv_converter.py --category "Result" --company "500325"

  # Convert with custom columns
  python csv_converter.py --format custom --columns "SLONGNAME,SCRIP_CD,NEWS_DT"

  # Convert and filter important announcements
  python csv_converter.py --filter-important --sort-by "NEWS_DT"

  # Convert existing data file
  python csv_converter.py --input-file data.json --format detailed

  # Create sample CSV
  python csv_converter.py --sample
        """
    )
    
    # Data source options
    parser.add_argument('--input-file', help='Input JSON file with announcement data')
    parser.add_argument('--sample', action='store_true', help='Create sample CSV file')
    
    # Fetch parameters
    parser.add_argument('--category', default='-1', help='Announcement category')
    parser.add_argument('--subcategory', default='', help='Announcement subcategory')
    parser.add_argument('--company', default='', help='Company code or name')
    parser.add_argument('--from-date', default='20250101', help='Start date (YYYYMMDD)')
    parser.add_argument('--to-date', default='20250131', help='End date (YYYYMMDD)')
    parser.add_argument('--announcement-type', default='C', help='Announcement type')
    
    # Output options
    parser.add_argument('--format', choices=['basic', 'detailed', 'full', 'custom'], 
                       default='detailed', help='CSV output format')
    parser.add_argument('--columns', help='Custom columns (comma-separated)')
    parser.add_argument('--sort-by', help='Column to sort by')
    parser.add_argument('--filter-important', action='store_true', 
                       help='Filter only important announcements')
    parser.add_argument('--filter-attachments', action='store_true', 
                       help='Filter only announcements with attachments')
    parser.add_argument('--date-format', default='%Y-%m-%d', help='Date format for output')
    parser.add_argument('--output-dir', default='output', help='Output directory')
    parser.add_argument('--filename-prefix', default='bse_announcements', 
                       help='Filename prefix')
    
    # Additional options
    parser.add_argument('--excel', action='store_true', help='Also create Excel file')
    parser.add_argument('--list-columns', action='store_true', help='List available columns')
    
    args = parser.parse_args()
    
    # Initialize converter
    converter = BSECSVConverter(args.output_dir)
    
    # List available columns
    if args.list_columns:
        columns = converter.get_available_columns()
        print("Available columns:")
        for col in columns:
            print(f"  - {col}")
        return
    
    # Create sample CSV
    if args.sample:
        print("Creating sample CSV file...")
        filepath = create_sample_csv()
        if filepath:
            print(f"Sample CSV created: {filepath}")
        return
    
    # Convert existing data file
    if args.input_file:
        print(f"Converting data from file: {args.input_file}")
        try:
            with open(args.input_file, 'r') as f:
                data = json.load(f)
            
            custom_columns = args.columns.split(',') if args.columns else None
            filepath = converter.convert_existing_data(
                data=data,
                output_format=args.format,
                custom_columns=custom_columns,
                sort_by=args.sort_by,
                filter_important=args.filter_important,
                filter_attachments=args.filter_attachments,
                date_format=args.date_format,
                filename=f"{args.filename_prefix}.csv"
            )
            
            if filepath and args.excel:
                converter.export_to_excel(filepath)
                
        except Exception as e:
            print(f"Error processing input file: {e}")
            return
    
    # Fetch and convert data
    else:
        print("Fetching and converting BSE announcements...")
        
        custom_columns = args.columns.split(',') if args.columns else None
        filepath = converter.fetch_and_convert(
            category=args.category,
            subcategory=args.subcategory,
            company=args.company,
            from_date=args.from_date,
            to_date=args.to_date,
            announcement_type=args.announcement_type,
            output_format=args.format,
            custom_columns=custom_columns,
            sort_by=args.sort_by,
            filter_important=args.filter_important,
            filter_attachments=args.filter_attachments,
            date_format=args.date_format,
            filename_prefix=args.filename_prefix
        )
        
        if filepath and args.excel:
            converter.export_to_excel(filepath)


if __name__ == "__main__":
    main()
