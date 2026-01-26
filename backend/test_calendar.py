import sys
import os
from datetime import datetime

# Add the current directory to sys.path to import calendar_service
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from calendar_service import get_property_summary, check_availability, PROPERTIES
    print("✅ Successfully imported calendar_service")
except ImportError as e:
    print(f"❌ Failed to import calendar_service: {e}")
    sys.exit(1)

def run_test():
    print("\n--- Running Calendar Sync Test ---\n")
    
    # 1. Test Property Summary (Fetching and Parsing)
    print("1. Testing Property Summary (Fetching iCal URLs)...")
    summaries = get_property_summary()
    for summary in summaries:
        print(f"Property: {summary['name']}")
        print(f"  - Bookings found: {summary['current_bookings']}")
        if summary['blocked_dates']:
            print(f"  - First few blocked dates: {summary['blocked_dates']}")
        else:
            print("  - No bookings found or fetching failed.")
        print("-" * 20)

    # 2. Test Availability Check
    print("\n2. Testing Availability Checking...")
    
    # Test a date that is likely available (far in the future)
    test_in = "2027-04-01"
    test_out = "2027-04-05"
    print(f"Checking availability for Penthouse from {test_in} to {test_out}...")
    result = check_availability("penthouse", test_in, test_out)
    print(f"  Result: {'AVAILABLE ✅' if result['available'] else 'BOOKED ❌'}")
    
    # Test known bookings from the analysis
    # Penthouse had: Jan 24, 2026 & Jan 26, 2026
    print("\nChecking known booking for Penthouse: 2026-01-24 to 2026-01-25...")
    result = check_availability("penthouse", "2026-01-24", "2026-01-25")
    print(f"  Result: {'AVAILABLE ✅' if result['available'] else 'BOOKED ❌ (Expected: BOOKED)'}")
    
    print("\nChecking known booking for Penthouse: 2026-01-26 to 2026-01-27...")
    result = check_availability("penthouse", "2026-01-26", "2026-01-27")
    print(f"  Result: {'AVAILABLE ✅' if result['available'] else 'BOOKED ❌ (Expected: BOOKED)'}")

    print("\n--- Test Completed ---")

if __name__ == "__main__":
    run_test()
