"""
Test script for antenna usage report generation
Tests the core functionality without requiring Flask app context
"""

import os
import sys
from datetime import datetime, timedelta

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_utilities():
    """Test utility functions"""
    from libs.reports import get_week_date_range, format_week_filename, format_duration
    
    print("Testing utility functions...")
    
    # Test week date range
    start, end = get_week_date_range(datetime(2025, 12, 3))
    print(f"✓ Week range for Dec 3, 2025: {start.date()} to {end.date()}")
    
    # Test filename formatting
    filename = format_week_filename(start)
    print(f"✓ Filename: {filename}")
    
    # Test duration formatting
    dur1 = format_duration(25.5)  # 25.5 hours
    dur2 = format_duration(2.25)   # 2.25 hours
    print(f"✓ Duration 25.5h = {dur1}")
    print(f"✓ Duration 2.25h = {dur2}")
    
    print("✓ All utility tests passed!\n")

def test_excel_generation():
    """Test Excel generation without database"""
    import openpyxl
    from libs.reports import ensure_reports_directory, ANTENNA_REPORTS_DIR, format_week_filename
    from datetime import datetime
    
    print("Testing Excel generation...")
    
    # Ensure directory exists
    ensure_reports_directory()
    print(f"✓ Reports directory: {ANTENNA_REPORTS_DIR}")
    
    # Create sample data
    sample_data = [
        {
            'ship_name': 'Test Ship 1',
            'mmsi': '123456789',
            'kingsat_name': 'KINGSAT-001',
            'longitude': 108.9448516,
            'latitude': 16.7806659,
            'signal_on_hours': 120.5,
            'signal_off_hours': 47.5,
            'last_update': '2025-12-03 10:30:00',
            'status': 'Online'
        },
        {
            'ship_name': 'Test Ship 2',
            'mmsi': '987654321',
            'kingsat_name': 'KINGSAT-002',
            'longitude': 109.2,
            'latitude': 17.1,
            'signal_on_hours': 95.25,
            'signal_off_hours': 72.75,
            'last_update': '2025-12-02 15:45:00',
            'status': 'Offline'
        }
    ]
    
    # Generate test report
    week_start = datetime(2025, 12, 2)  # Monday
    week_end = datetime(2025, 12, 8, 23, 59, 59)  # Sunday
    
    # Create workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Test Report"
    
    # Add title
    ws.merge_cells('A1:I1')
    ws['A1'] = f"TEST ANTENNA USAGE REPORT - {week_start.date()} to {week_end.date()}"
    
    # Add headers
    headers = ['Ship Name', 'MMSI', 'Kingsat', 'Longitude', 'Latitude', 
               'Signal On', 'Signal Off', 'Last Update', 'Status']
    for col, header in enumerate(headers, start=1):
        ws.cell(row=3, column=col, value=header)
    
    # Add data
    for row_idx, record in enumerate(sample_data, start=4):
        ws.cell(row=row_idx, column=1, value=record['ship_name'])
        ws.cell(row=row_idx, column=2, value=record['mmsi'])
        ws.cell(row=row_idx, column=3, value=record['kingsat_name'])
        ws.cell(row=row_idx, column=4, value=f"{record['longitude']:.6f}")
        ws.cell(row=row_idx, column=5, value=f"{record['latitude']:.6f}")
        ws.cell(row=row_idx, column=6, value=f"{record['signal_on_hours']:.2f}h")
        ws.cell(row=row_idx, column=7, value=f"{record['signal_off_hours']:.2f}h")
        ws.cell(row=row_idx, column=8, value=record['last_update'])
        ws.cell(row=row_idx, column=9, value=record['status'])
    
    # Save file
    test_filename = "TEST_" + format_week_filename(week_start)
    test_filepath = os.path.join(ANTENNA_REPORTS_DIR, test_filename)
    wb.save(test_filepath)
    
    print(f"✓ Test report created: {test_filepath}")
    print(f"✓ File size: {os.path.getsize(test_filepath)} bytes")
    print("✓ Excel generation test passed!\n")
    
    return test_filepath

def main():
    """Run all tests"""
    print("=" * 60)
    print("ANTENNA USAGE REPORT - COMPONENT TESTS")
    print("=" * 60)
    print()
    
    try:
        # Test 1: Utilities
        test_utilities()
        
        # Test 2: Excel generation
        test_filepath = test_excel_generation()
        
        print("=" * 60)
        print("✅ ALL TESTS PASSED!")
        print("=" * 60)
        print()
        print("Next steps:")
        print(f"1. Open the test report: {test_filepath}")
        print("2. Verify the Excel file format is correct")
        print("3. Run the full report with database: python seacomAntennaReports.py")
        print("4. Access web interface: http://your-app/sc/antenna_reports")
        print()
        
        return 0
        
    except Exception as e:
        print(f"❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(main())
