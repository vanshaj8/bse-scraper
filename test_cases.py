#!/usr/bin/env python3
"""
BSE Announcements Scraper - Test Cases
This file contains comprehensive test cases to verify the functionality of the BSE scraper.

Test Categories:
1. Unit Tests - Testing individual functions
2. Integration Tests - Testing API connectivity and data flow
3. Data Processing Tests - Testing data transformation and analysis
4. Configuration Tests - Testing configuration loading and validation
5. Error Handling Tests - Testing error scenarios and edge cases
"""

import unittest
import pandas as pd
import requests
import tempfile
import os
import sys
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock

# Import the scraper functions
try:
    from bse_scraper_enhanced import (
        fetch_announcements, 
        process_announcements_data, 
        save_data, 
        create_summary_report,
        print_summary
    )
    from config import *
except ImportError as e:
    print(f"Error importing scraper modules: {e}")
    print("Make sure all files are in the same directory")
    sys.exit(1)


class TestBSEScraper(unittest.TestCase):
    """Test cases for BSE Announcements Scraper"""
    
    def setUp(self):
        """Set up test fixtures before each test method"""
        # Create a temporary directory for test outputs
        self.test_output_dir = tempfile.mkdtemp()
        
        # Sample test data that mimics BSE API response
        self.sample_announcement_data = [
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
    
    def tearDown(self):
        """Clean up after each test method"""
        # Remove temporary test files
        import shutil
        if os.path.exists(self.test_output_dir):
            shutil.rmtree(self.test_output_dir)
    
    # ============================================================================
    # UNIT TESTS - Testing individual functions
    # ============================================================================
    
    def test_process_announcements_data_basic(self):
        """Test basic data processing functionality"""
        print("\n=== Testing Basic Data Processing ===")
        
        # Create DataFrame from sample data
        df = pd.DataFrame(self.sample_announcement_data)
        
        # Process the data
        processed_df = process_announcements_data(df)
        
        # Verify the DataFrame is not empty
        self.assertFalse(processed_df.empty, "Processed DataFrame should not be empty")
        
        # Verify new columns were added
        expected_columns = ['is_corp_action', 'has_attachment', 'is_important', 'year', 'month']
        for col in expected_columns:
            self.assertIn(col, processed_df.columns, f"Column {col} should be present")
        
        # Verify data types
        self.assertTrue(processed_df['is_corp_action'].dtype == bool, "is_corp_action should be boolean")
        self.assertTrue(processed_df['has_attachment'].dtype == bool, "has_attachment should be boolean")
        self.assertTrue(processed_df['is_important'].dtype == bool, "is_important should be boolean")
        
        print("✓ Basic data processing test passed")
    
    def test_process_announcements_data_corporate_actions(self):
        """Test corporate action flagging"""
        print("\n=== Testing Corporate Action Detection ===")
        
        df = pd.DataFrame(self.sample_announcement_data)
        processed_df = process_announcements_data(df)
        
        # Check if corporate actions are correctly flagged
        corp_actions = processed_df[processed_df['CATEGORYNAME'] == 'Corp. Action']
        if not corp_actions.empty:
            self.assertTrue(
                corp_actions['is_corp_action'].all(), 
                "All Corp. Action announcements should be flagged as corporate actions"
            )
        
        print("✓ Corporate action detection test passed")
    
    def test_process_announcements_data_attachments(self):
        """Test attachment detection"""
        print("\n=== Testing Attachment Detection ===")
        
        df = pd.DataFrame(self.sample_announcement_data)
        processed_df = process_announcements_data(df)
        
        # Check attachment detection
        # Reliance has attachment (Fld_Attachsize = "1024")
        reliance_row = processed_df[processed_df['SCRIP_CD'] == '500325'].iloc[0]
        self.assertTrue(reliance_row['has_attachment'], "Reliance should have attachment flagged")
        
        # TCS has no attachment (Fld_Attachsize = "0")
        tcs_row = processed_df[processed_df['SCRIP_CD'] == '532540'].iloc[0]
        self.assertFalse(tcs_row['has_attachment'], "TCS should not have attachment flagged")
        
        print("✓ Attachment detection test passed")
    
    def test_process_announcements_data_important_flagging(self):
        """Test important announcement flagging"""
        print("\n=== Testing Important Announcement Detection ===")
        
        df = pd.DataFrame(self.sample_announcement_data)
        processed_df = process_announcements_data(df)
        
        # Check if important categories are flagged
        result_announcements = processed_df[processed_df['CATEGORYNAME'] == 'Result']
        board_meetings = processed_df[processed_df['CATEGORYNAME'] == 'Board Meeting']
        corp_actions = processed_df[processed_df['CATEGORYNAME'] == 'Corp. Action']
        
        # All should be flagged as important
        if not result_announcements.empty:
            self.assertTrue(result_announcements['is_important'].all(), "Result announcements should be important")
        if not board_meetings.empty:
            self.assertTrue(board_meetings['is_important'].all(), "Board meetings should be important")
        if not corp_actions.empty:
            self.assertTrue(corp_actions['is_important'].all(), "Corporate actions should be important")
        
        print("✓ Important announcement detection test passed")
    
    def test_process_announcements_data_date_processing(self):
        """Test date processing and year/month extraction"""
        print("\n=== Testing Date Processing ===")
        
        df = pd.DataFrame(self.sample_announcement_data)
        processed_df = process_announcements_data(df)
        
        # Check if date columns are created
        self.assertIn('year', processed_df.columns, "Year column should be created")
        self.assertIn('month', processed_df.columns, "Month column should be created")
        
        # Check if dates are properly parsed
        # All sample dates are from January 2025
        self.assertTrue((processed_df['year'] == 2025).all(), "All years should be 2025")
        self.assertTrue((processed_df['month'] == 1).all(), "All months should be 1 (January)")
        
        print("✓ Date processing test passed")
    
    def test_process_announcements_data_empty_dataframe(self):
        """Test processing of empty DataFrame"""
        print("\n=== Testing Empty DataFrame Processing ===")
        
        # Create empty DataFrame
        empty_df = pd.DataFrame()
        
        # Process empty DataFrame
        processed_df = process_announcements_data(empty_df)
        
        # Should return empty DataFrame without errors
        self.assertTrue(processed_df.empty, "Empty DataFrame should remain empty")
        
        print("✓ Empty DataFrame processing test passed")
    
    # ============================================================================
    # INTEGRATION TESTS - Testing API and data flow
    # ============================================================================
    
    @patch('requests.get')
    def test_fetch_announcements_mock_api(self, mock_get):
        """Test fetch_announcements with mocked API response"""
        print("\n=== Testing API Integration (Mocked) ===")
        
        # Mock successful API response
        mock_response = MagicMock()
        mock_response.json.return_value = {"Table": self.sample_announcement_data}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        # Test the function
        result = fetch_announcements(
            category="Result",
            subcategory="",
            company="500325",
            from_date="20250101",
            to_date="20250131",
            announcement_type="C"
        )
        
        # Verify the result
        self.assertEqual(len(result), 3, "Should return 3 announcements")
        self.assertEqual(result[0]['SLONGNAME'], "Reliance Industries Limited")
        
        # Verify API was called
        mock_get.assert_called()
        
        print("✓ API integration test passed")
    
    @patch('requests.get')
    def test_fetch_announcements_pagination(self, mock_get):
        """Test pagination handling in fetch_announcements"""
        print("\n=== Testing Pagination Handling ===")
        
        # Mock paginated responses
        first_page = {"Table": self.sample_announcement_data[:2]}  # First 2 items
        second_page = {"Table": self.sample_announcement_data[2:]}  # Last 1 item
        empty_page = {"Table": []}  # No more data
        
        mock_response1 = MagicMock()
        mock_response1.json.return_value = first_page
        mock_response1.raise_for_status.return_value = None
        
        mock_response2 = MagicMock()
        mock_response2.json.return_value = second_page
        mock_response2.raise_for_status.return_value = None
        
        mock_response3 = MagicMock()
        mock_response3.json.return_value = empty_page
        mock_response3.raise_for_status.return_value = None
        
        mock_get.side_effect = [mock_response1, mock_response2, mock_response3]
        
        # Test the function
        result = fetch_announcements(
            category="Result",
            subcategory="",
            company="500325",
            from_date="20250101",
            to_date="20250131",
            announcement_type="C"
        )
        
        # Verify all data was collected
        self.assertEqual(len(result), 3, "Should return all 3 announcements from pagination")
        
        # Verify API was called multiple times
        self.assertEqual(mock_get.call_count, 3, "API should be called 3 times for pagination")
        
        print("✓ Pagination handling test passed")
    
    @patch('requests.get')
    def test_fetch_announcements_api_error(self, mock_get):
        """Test error handling in fetch_announcements"""
        print("\n=== Testing API Error Handling ===")
        
        # Mock API error
        mock_get.side_effect = requests.exceptions.RequestException("API Error")
        
        # Test the function
        result = fetch_announcements(
            category="Result",
            subcategory="",
            company="500325",
            from_date="20250101",
            to_date="20250131",
            announcement_type="C"
        )
        
        # Should return empty list on error
        self.assertEqual(result, [], "Should return empty list on API error")
        
        print("✓ API error handling test passed")
    
    # ============================================================================
    # DATA PROCESSING TESTS - Testing data transformation and analysis
    # ============================================================================
    
    def test_save_data_functionality(self):
        """Test data saving functionality"""
        print("\n=== Testing Data Saving ===")
        
        df = pd.DataFrame(self.sample_announcement_data)
        processed_df = process_announcements_data(df)
        
        # Test saving data
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        csv_file, report_file = save_data(processed_df, timestamp)
        
        # Verify files were created
        self.assertTrue(os.path.exists(csv_file), "CSV file should be created")
        self.assertTrue(os.path.exists(report_file), "Report file should be created")
        
        # Verify CSV content
        saved_df = pd.read_csv(csv_file)
        self.assertEqual(len(saved_df), len(processed_df), "Saved CSV should have same number of rows")
        
        # Verify report content
        with open(report_file, 'r') as f:
            report_content = f.read()
            self.assertIn("BSE ANNOUNCEMENTS SUMMARY REPORT", report_content)
            self.assertIn("Total announcements: 3", report_content)
        
        # Clean up
        os.remove(csv_file)
        os.remove(report_file)
        
        print("✓ Data saving test passed")
    
    def test_create_summary_report_content(self):
        """Test summary report content generation"""
        print("\n=== Testing Summary Report Generation ===")
        
        df = pd.DataFrame(self.sample_announcement_data)
        processed_df = process_announcements_data(df)
        
        # Create report
        report_file = os.path.join(self.test_output_dir, "test_report.txt")
        create_summary_report(processed_df, report_file)
        
        # Verify report content
        with open(report_file, 'r') as f:
            content = f.read()
            
            # Check for required sections
            self.assertIn("BSE ANNOUNCEMENTS SUMMARY REPORT", content)
            self.assertIn("Total announcements: 3", content)
            self.assertIn("ANNOUNCEMENTS BY CATEGORY:", content)
            self.assertIn("Result: 1", content)
            self.assertIn("Board Meeting: 1", content)
            self.assertIn("Corp. Action: 1", content)
        
        print("✓ Summary report generation test passed")
    
    def test_print_summary_functionality(self):
        """Test print summary functionality (capture output)"""
        print("\n=== Testing Print Summary ===")
        
        df = pd.DataFrame(self.sample_announcement_data)
        processed_df = process_announcements_data(df)
        
        # Capture print output
        from io import StringIO
        import sys
        
        captured_output = StringIO()
        sys.stdout = captured_output
        
        try:
            print_summary(processed_df)
            output = captured_output.getvalue()
            
            # Verify output contains expected information
            self.assertIn("BSE ANNOUNCEMENTS SUMMARY", output)
            self.assertIn("Total announcements: 3", output)
            self.assertIn("Corporate actions: 1", output)
            self.assertIn("With attachments: 2", output)
        finally:
            sys.stdout = sys.__stdout__
        
        print("✓ Print summary test passed")
    
    # ============================================================================
    # CONFIGURATION TESTS - Testing configuration loading and validation
    # ============================================================================
    
    def test_configuration_loading(self):
        """Test configuration file loading"""
        print("\n=== Testing Configuration Loading ===")
        
        # Test that configuration variables are accessible
        self.assertIsInstance(API_URL, str, "API_URL should be a string")
        self.assertIsInstance(ALL_CATEGORIES, list, "ALL_CATEGORIES should be a list")
        self.assertIsInstance(COMPANIES, list, "COMPANIES should be a list")
        self.assertIsInstance(DATE_RANGES, list, "DATE_RANGES should be a list")
        self.assertIsInstance(ANNOUNCEMENT_TYPE, list, "ANNOUNCEMENT_TYPE should be a list")
        
        # Test configuration values
        self.assertIn("-1", ALL_CATEGORIES, "ALL_CATEGORIES should contain '-1' for all categories")
        self.assertIn("C", ANNOUNCEMENT_TYPE, "ANNOUNCEMENT_TYPE should contain 'C' for corporate")
        
        print("✓ Configuration loading test passed")
    
    def test_configuration_date_format(self):
        """Test date format validation in configuration"""
        print("\n=== Testing Date Format Validation ===")
        
        # Test that date ranges are in correct format (YYYYMMDD)
        for from_date, to_date in DATE_RANGES:
            self.assertEqual(len(from_date), 8, f"From date {from_date} should be 8 characters")
            self.assertEqual(len(to_date), 8, f"To date {to_date} should be 8 characters")
            
            # Test that dates are numeric
            self.assertTrue(from_date.isdigit(), f"From date {from_date} should be numeric")
            self.assertTrue(to_date.isdigit(), f"To date {to_date} should be numeric")
            
            # Test that from_date <= to_date
            self.assertLessEqual(from_date, to_date, f"From date {from_date} should be <= to date {to_date}")
        
        print("✓ Date format validation test passed")
    
    # ============================================================================
    # ERROR HANDLING TESTS - Testing error scenarios and edge cases
    # ============================================================================
    
    def test_process_announcements_data_missing_columns(self):
        """Test processing with missing columns"""
        print("\n=== Testing Missing Columns Handling ===")
        
        # Create DataFrame with missing columns
        incomplete_data = [
            {
                "SLONGNAME": "Test Company",
                "SCRIP_CD": "123456",
                # Missing NEWS_DT, CATEGORYNAME, etc.
            }
        ]
        
        df = pd.DataFrame(incomplete_data)
        
        # Should not raise an error
        try:
            processed_df = process_announcements_data(df)
            self.assertFalse(processed_df.empty, "Should handle missing columns gracefully")
        except Exception as e:
            self.fail(f"Should not raise exception for missing columns: {e}")
        
        print("✓ Missing columns handling test passed")
    
    def test_process_announcements_data_invalid_dates(self):
        """Test processing with invalid date formats"""
        print("\n=== Testing Invalid Date Handling ===")
        
        # Create data with invalid dates
        invalid_date_data = [
            {
                "SLONGNAME": "Test Company",
                "SCRIP_CD": "123456",
                "NEWS_DT": "invalid-date",
                "CATEGORYNAME": "Result",
                "NEWSSUB": "Test",
                "Fld_Attachsize": "0"
            }
        ]
        
        df = pd.DataFrame(invalid_date_data)
        
        # Should handle invalid dates gracefully
        try:
            processed_df = process_announcements_data(df)
            self.assertFalse(processed_df.empty, "Should handle invalid dates gracefully")
            
            # Check that year/month columns are created but may contain NaN
            self.assertIn('year', processed_df.columns)
            self.assertIn('month', processed_df.columns)
        except Exception as e:
            self.fail(f"Should not raise exception for invalid dates: {e}")
        
        print("✓ Invalid date handling test passed")
    
    def test_process_announcements_data_null_values(self):
        """Test processing with null/None values"""
        print("\n=== Testing Null Values Handling ===")
        
        # Create data with null values
        null_data = [
            {
                "SLONGNAME": None,
                "SCRIP_CD": "123456",
                "NEWS_DT": "15/01/2025",
                "CATEGORYNAME": None,
                "NEWSSUB": "Test",
                "Fld_Attachsize": None
            }
        ]
        
        df = pd.DataFrame(null_data)
        
        # Should handle null values gracefully
        try:
            processed_df = process_announcements_data(df)
            self.assertFalse(processed_df.empty, "Should handle null values gracefully")
        except Exception as e:
            self.fail(f"Should not raise exception for null values: {e}")
        
        print("✓ Null values handling test passed")
    
    # ============================================================================
    # PERFORMANCE TESTS - Testing with larger datasets
    # ============================================================================
    
    def test_process_announcements_data_large_dataset(self):
        """Test processing with larger dataset"""
        print("\n=== Testing Large Dataset Processing ===")
        
        # Create larger dataset (1000 records)
        large_data = []
        for i in range(1000):
            large_data.append({
                "SLONGNAME": f"Company {i}",
                "SCRIP_CD": f"{100000 + i}",
                "NEWS_DT": "15/01/2025",
                "CATEGORYNAME": "Result" if i % 3 == 0 else "Board Meeting" if i % 3 == 1 else "Corp. Action",
                "NEWSSUB": f"Announcement {i}",
                "Fld_Attachsize": str(i * 100) if i % 2 == 0 else "0"
            })
        
        df = pd.DataFrame(large_data)
        
        # Test processing time
        import time
        start_time = time.time()
        processed_df = process_announcements_data(df)
        end_time = time.time()
        
        processing_time = end_time - start_time
        
        # Verify results
        self.assertEqual(len(processed_df), 1000, "Should process all 1000 records")
        self.assertLess(processing_time, 5.0, f"Processing should be fast (< 5 seconds), took {processing_time:.2f}s")
        
        print(f"✓ Large dataset processing test passed (processed 1000 records in {processing_time:.2f}s)")
    
    # ============================================================================
    # INTEGRATION TESTS - Testing end-to-end functionality
    # ============================================================================
    
    def test_end_to_end_workflow(self):
        """Test complete workflow from data fetch to output"""
        print("\n=== Testing End-to-End Workflow ===")
        
        # Mock the entire workflow
        with patch('requests.get') as mock_get:
            # Mock API response
            mock_response = MagicMock()
            mock_response.json.return_value = {"Table": self.sample_announcement_data}
            mock_response.raise_for_status.return_value = None
            mock_get.return_value = mock_response
            
            # Test complete workflow
            # 1. Fetch data
            raw_data = fetch_announcements(
                category="Result",
                subcategory="",
                company="500325",
                from_date="20250101",
                to_date="20250131",
                announcement_type="C"
            )
            
            # 2. Convert to DataFrame
            df = pd.DataFrame(raw_data)
            
            # 3. Process data
            processed_df = process_announcements_data(df)
            
            # 4. Save data
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            csv_file, report_file = save_data(processed_df, timestamp)
            
            # Verify results
            self.assertEqual(len(raw_data), 3, "Should fetch 3 announcements")
            self.assertEqual(len(processed_df), 3, "Should process 3 announcements")
            self.assertTrue(os.path.exists(csv_file), "CSV file should be created")
            self.assertTrue(os.path.exists(report_file), "Report file should be created")
            
            # Clean up
            os.remove(csv_file)
            os.remove(report_file)
        
        print("✓ End-to-end workflow test passed")


def run_test_suite():
    """Run the complete test suite"""
    print("BSE Announcements Scraper - Test Suite")
    print("=" * 50)
    
    # Create test suite
    test_suite = unittest.TestLoader().loadTestsFromTestCase(TestBSEScraper)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.failures:
        print("\nFAILURES:")
        for test, traceback in result.failures:
            print(f"- {test}: {traceback}")
    
    if result.errors:
        print("\nERRORS:")
        for test, traceback in result.errors:
            print(f"- {test}: {traceback}")
    
    if result.wasSuccessful():
        print("\n✓ All tests passed!")
        return True
    else:
        print("\n✗ Some tests failed!")
        return False


if __name__ == "__main__":
    # Run the test suite
    success = run_test_suite()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)
