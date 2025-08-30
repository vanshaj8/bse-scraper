#!/usr/bin/env python3
"""
BSE Announcements Scraper - Test Runner
This script provides an easy way to run specific test categories or all tests.

Usage:
    python run_tests.py                    # Run all tests
    python run_tests.py --unit             # Run only unit tests
    python run_tests.py --integration      # Run only integration tests
    python run_tests.py --data             # Run only data processing tests
    python run_tests.py --config           # Run only configuration tests
    python run_tests.py --error            # Run only error handling tests
    python run_tests.py --performance      # Run only performance tests
    python run_tests.py --verbose          # Run with verbose output
    python run_tests.py --quick            # Run quick tests only (skip performance)
"""

import sys
import argparse
import unittest
from test_cases import TestBSEScraper


def get_test_methods_by_category():
    """Categorize test methods by their type"""
    test_categories = {
        'unit': [
            'test_process_announcements_data_basic',
            'test_process_announcements_data_corporate_actions',
            'test_process_announcements_data_attachments',
            'test_process_announcements_data_important_flagging',
            'test_process_announcements_data_date_processing',
            'test_process_announcements_data_empty_dataframe'
        ],
        'integration': [
            'test_fetch_announcements_mock_api',
            'test_fetch_announcements_pagination',
            'test_fetch_announcements_api_error',
            'test_end_to_end_workflow'
        ],
        'data': [
            'test_save_data_functionality',
            'test_create_summary_report_content',
            'test_print_summary_functionality'
        ],
        'config': [
            'test_configuration_loading',
            'test_configuration_date_format'
        ],
        'error': [
            'test_process_announcements_data_missing_columns',
            'test_process_announcements_data_invalid_dates',
            'test_process_announcements_data_null_values'
        ],
        'performance': [
            'test_process_announcements_data_large_dataset'
        ]
    }
    return test_categories


def run_specific_tests(test_category, verbose=False):
    """Run tests from a specific category"""
    print(f"Running {test_category} tests...")
    print("=" * 50)
    
    # Get test categories
    test_categories = get_test_methods_by_category()
    
    if test_category not in test_categories:
        print(f"Error: Unknown test category '{test_category}'")
        print(f"Available categories: {', '.join(test_categories.keys())}")
        return False
    
    # Create test suite with specific tests
    test_suite = unittest.TestSuite()
    test_loader = unittest.TestLoader()
    
    for test_method in test_categories[test_category]:
        try:
            test_suite.addTest(test_loader.loadTestsFromName(f"TestBSEScraper.{test_method}"))
        except AttributeError:
            print(f"Warning: Test method '{test_method}' not found")
    
    # Run tests
    verbosity = 2 if verbose else 1
    runner = unittest.TextTestRunner(verbosity=verbosity)
    result = runner.run(test_suite)
    
    return result.wasSuccessful()


def run_all_tests(verbose=False, quick=False):
    """Run all tests"""
    print("Running all tests...")
    print("=" * 50)
    
    # Get test categories
    test_categories = get_test_methods_by_category()
    
    # Create test suite
    test_suite = unittest.TestSuite()
    test_loader = unittest.TestLoader()
    
    # Add all test methods
    for category, test_methods in test_categories.items():
        if quick and category == 'performance':
            print("Skipping performance tests (quick mode)")
            continue
            
        for test_method in test_methods:
            try:
                test_suite.addTest(test_loader.loadTestsFromName(f"TestBSEScraper.{test_method}"))
            except AttributeError:
                print(f"Warning: Test method '{test_method}' not found")
    
    # Run tests
    verbosity = 2 if verbose else 1
    runner = unittest.TextTestRunner(verbosity=verbosity)
    result = runner.run(test_suite)
    
    return result.wasSuccessful()


def print_test_summary():
    """Print summary of available tests"""
    test_categories = get_test_methods_by_category()
    
    print("Available Test Categories:")
    print("=" * 30)
    
    for category, test_methods in test_categories.items():
        print(f"\n{category.upper()} TESTS ({len(test_methods)} tests):")
        for test_method in test_methods:
            print(f"  - {test_method}")
    
    print(f"\nTotal tests available: {sum(len(methods) for methods in test_categories.values())}")


def main():
    """Main function to parse arguments and run tests"""
    parser = argparse.ArgumentParser(
        description="BSE Announcements Scraper Test Runner",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run_tests.py                    # Run all tests
  python run_tests.py --unit             # Run only unit tests
  python run_tests.py --integration      # Run only integration tests
  python run_tests.py --verbose          # Run with verbose output
  python run_tests.py --quick            # Run quick tests (skip performance)
  python run_tests.py --list             # List all available tests
        """
    )
    
    # Test category arguments
    parser.add_argument('--unit', action='store_true', help='Run unit tests only')
    parser.add_argument('--integration', action='store_true', help='Run integration tests only')
    parser.add_argument('--data', action='store_true', help='Run data processing tests only')
    parser.add_argument('--config', action='store_true', help='Run configuration tests only')
    parser.add_argument('--error', action='store_true', help='Run error handling tests only')
    parser.add_argument('--performance', action='store_true', help='Run performance tests only')
    
    # Output options
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    parser.add_argument('--quick', '-q', action='store_true', help='Quick mode (skip performance tests)')
    parser.add_argument('--list', '-l', action='store_true', help='List all available tests')
    
    args = parser.parse_args()
    
    # Handle list option
    if args.list:
        print_test_summary()
        return
    
    # Determine which tests to run
    test_category = None
    if args.unit:
        test_category = 'unit'
    elif args.integration:
        test_category = 'integration'
    elif args.data:
        test_category = 'data'
    elif args.config:
        test_category = 'config'
    elif args.error:
        test_category = 'error'
    elif args.performance:
        test_category = 'performance'
    
    # Run tests
    try:
        if test_category:
            success = run_specific_tests(test_category, args.verbose)
        else:
            success = run_all_tests(args.verbose, args.quick)
        
        # Print final result
        print("\n" + "=" * 50)
        if success:
            print("✓ All tests passed!")
            sys.exit(0)
        else:
            print("✗ Some tests failed!")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\nTest run interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nError running tests: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
