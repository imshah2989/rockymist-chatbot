import os
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from icalendar import Calendar
from dotenv import load_dotenv

load_dotenv()

# Property configuration with iCal URLs from environment
PROPERTIES = {
    "penthouse": {
        "name": "Penthouse Dream",
        "display_name": "Penthouse Dream (4-Bed)",
        "capacity": 12,
        "bedrooms": 4,
        "ical_url": os.getenv("ICAL_PENTHOUSE_URL"),
        "airbnb_url": "https://www.airbnb.com/rooms/959398003496496444"
    },
    "family_suite": {
        "name": "Family Suite",
        "display_name": "Family Suite (3-Bed)",
        "capacity": 9,
        "bedrooms": 3,
        "ical_url": os.getenv("ICAL_FAMILY_SUITE_URL"),
        "airbnb_url": "https://www.airbnb.com/rooms/961513519631246657"
    },
    "executive_suite": {
        "name": "Executive Suite",
        "display_name": "Executive Suite (1-Bed)",
        "capacity": 4,
        "bedrooms": 1,
        "ical_url": os.getenv("ICAL_EXECUTIVE_SUITE_URL"),
        "airbnb_url": "https://www.airbnb.com/rooms/961532556480626263"
    }
}

# Cache for calendar data (simple in-memory cache)
_calendar_cache = {}
_cache_timeout = 3600  # 1 hour in seconds


def fetch_ical(url: str) -> Optional[str]:
    """
    Fetch iCal data from a URL.
    
    Args:
        url: The iCal URL to fetch from
        
    Returns:
        The iCal data as a string, or None if fetch fails
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Error fetching iCal from {url}: {str(e)}")
        return None


def parse_ical(ical_data: str) -> List[Dict]:
    """
    Parse iCal data and extract blocked/booked dates.
    
    Args:
        ical_data: The iCal data as a string
        
    Returns:
        List of dictionaries containing event information
    """
    try:
        cal = Calendar.from_ical(ical_data)
        events = []
        
        for component in cal.walk():
            if component.name == "VEVENT":
                start_date = component.get('dtstart').dt
                end_date = component.get('dtend').dt
                summary = str(component.get('summary', 'Blocked'))
                
                # Convert to datetime if date only
                if isinstance(start_date, datetime):
                    start_date = start_date.date()
                if isinstance(end_date, datetime):
                    end_date = end_date.date()
                
                events.append({
                    'start': start_date,
                    'end': end_date,
                    'summary': summary
                })
        
        return events
    except Exception as e:
        print(f"Error parsing iCal data: {str(e)}")
        return []


def get_blocked_dates(property_key: str, use_cache: bool = True) -> List[Dict]:
    """
    Get all blocked/booked dates for a specific property.
    
    Args:
        property_key: Key of the property (e.g., 'penthouse', 'family_suite', 'executive_suite')
        use_cache: Whether to use cached data if available
        
    Returns:
        List of blocked date ranges
    """
    if property_key not in PROPERTIES:
        return []
    
    # Check cache
    cache_key = f"{property_key}_blocked_dates"
    if use_cache and cache_key in _calendar_cache:
        cached_data, cached_time = _calendar_cache[cache_key]
        if datetime.now().timestamp() - cached_time < _cache_timeout:
            return cached_data
    
    # Fetch fresh data
    property_info = PROPERTIES[property_key]
    ical_url = property_info.get('ical_url')
    
    if not ical_url:
        return []
    
    ical_data = fetch_ical(ical_url)
    if not ical_data:
        return []
    
    blocked_dates = parse_ical(ical_data)
    
    # Cache the results
    _calendar_cache[cache_key] = (blocked_dates, datetime.now().timestamp())
    
    return blocked_dates


def check_availability(property_key: str, check_in: str, check_out: str) -> Dict:
    """
    Check if a property is available for the given date range.
    
    Args:
        property_key: Key of the property
        check_in: Check-in date in YYYY-MM-DD format
        check_out: Check-out date in YYYY-MM-DD format
        
    Returns:
        Dictionary with availability status and details
    """
    try:
        # Parse dates
        check_in_date = datetime.strptime(check_in, "%Y-%m-%d").date()
        check_out_date = datetime.strptime(check_out, "%Y-%m-%d").date()
        
        if check_out_date <= check_in_date:
            return {
                "available": False,
                "error": "Check-out date must be after check-in date"
            }
        
        # Get blocked dates
        blocked_dates = get_blocked_dates(property_key)
        
        # Check if requested dates overlap with any blocked dates
        for blocked in blocked_dates:
            blocked_start = blocked['start']
            blocked_end = blocked['end']
            
            # Check for overlap
            if not (check_out_date <= blocked_start or check_in_date >= blocked_end):
                return {
                    "available": False,
                    "property": PROPERTIES[property_key]["display_name"],
                    "reason": "Property is booked for those dates",
                    "conflict_start": str(blocked_start),
                    "conflict_end": str(blocked_end)
                }
        
        return {
            "available": True,
            "property": PROPERTIES[property_key]["display_name"],
            "check_in": check_in,
            "check_out": check_out
        }
        
    except ValueError as e:
        return {
            "available": False,
            "error": f"Invalid date format. Use YYYY-MM-DD: {str(e)}"
        }
    except Exception as e:
        return {
            "available": False,
            "error": f"Error checking availability: {str(e)}"
        }


def get_available_properties(check_in: str, check_out: str) -> List[Dict]:
    """
    Get all available properties for the given date range.
    
    Args:
        check_in: Check-in date in YYYY-MM-DD format
        check_out: Check-out date in YYYY-MM-DD format
        
    Returns:
        List of available properties with their details
    """
    available = []
    
    for property_key in PROPERTIES.keys():
        result = check_availability(property_key, check_in, check_out)
        if result.get("available"):
            property_info = PROPERTIES[property_key].copy()
            property_info["check_in"] = check_in
            property_info["check_out"] = check_out
            available.append(property_info)
    
    return available


def get_property_summary() -> List[Dict]:
    """
    Get summary of all properties with their current booking status.
    
    Returns:
        List of property summaries
    """
    summaries = []
    
    for property_key, property_info in PROPERTIES.items():
        blocked_dates = get_blocked_dates(property_key)
        
        summaries.append({
            "key": property_key,
            "name": property_info["display_name"],
            "capacity": property_info["capacity"],
            "bedrooms": property_info["bedrooms"],
            "airbnb_url": property_info.get("airbnb_url", ""),
            "current_bookings": len(blocked_dates),
            "blocked_dates": [
                f"{b['start']} to {b['end']}" for b in blocked_dates[:5]  # Show first 5
            ]
        })
    
    return summaries
