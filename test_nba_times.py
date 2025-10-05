#!/usr/bin/env python3

import requests
from datetime import datetime
import pytz

def test_nba_start_times():
    """Test NBA start time parsing"""
    print("Testing NBA start time parsing...")
    
    try:
        url = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        events = data.get('events', [])
        
        print(f"Found {len(events)} NBA events")
        
        for i, event in enumerate(events[:3]):
            competition = event['competitions'][0]
            status_info = competition['status']['type']
            status_type = status_info['name']
            
            print(f"\nEvent {i+1}:")
            print(f"  Status Type: {status_type}")
            print(f"  Status Detail: {status_info['detail']}")
            print(f"  Raw Date: {event.get('date', 'N/A')}")
            
            # Test start time parsing
            if status_type == 'STATUS_SCHEDULED':
                game_datetime_str = event.get('date', '')
                if game_datetime_str:
                    try:
                        game_datetime_utc = datetime.fromisoformat(game_datetime_str.replace('Z', '+00:00'))
                        est = pytz.timezone('US/Eastern')
                        game_datetime_est = game_datetime_utc.astimezone(est)
                        start_time = game_datetime_est.strftime('%I:%M %p EST').lstrip('0')
                        print(f"  Parsed Start Time: {start_time}")
                    except Exception as e:
                        print(f"  Error parsing time: {e}")
                else:
                    print("  No date found")
            else:
                print(f"  Not scheduled (status: {status_type})")
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_nba_start_times()