"""
Quick test of alarm extraction functionality
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime, timedelta
import pandas as pd

# Import functions from extract_datapoints
from extract_datapoints import get_bearer_token, fetch_alerts_paginated, PROXIES
import asyncio

def test_alarm_extraction():
    print("\n=== TESTING ALARM EXTRACTION ===\n")

    # Credentials
    username = "giovanni.piva@se.com"
    password = "Lapolapo79!"

    print("1. Authenticating...")
    token = get_bearer_token(username, password)

    if not token:
        print("Authentication failed!")
        return

    print("   SUCCESS! Token received.\n")

    # Set up time range (use format from working notebook)
    print("2. Setting up time range...")
    # Use string format that worked in the notebook
    start_time_str = "2024-12-01T00:00:00.000Z"
    end_time_str = "2025-01-14T00:00:00.000Z"

    # Convert to datetime for our function
    start_time = datetime.strptime(start_time_str, "%Y-%m-%dT%H:%M:%S.%fZ")
    end_time = datetime.strptime(end_time_str, "%Y-%m-%dT%H:%M:%S.%fZ")

    print(f"   Start: {start_time}")
    print(f"   End: {end_time}\n")

    # Test fetching active alarms
    print("3. Fetching ACTIVE alarms (last 2 hours)...")

    # Windows async fix
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    try:
        alarms_df = asyncio.run(fetch_alerts_paginated(
            start_time=start_time,
            end_time=end_time,
            token=token,
            status_filter="Active",
            max_alerts=5000,
            use_proxy=True
        ))

        print(f"\n4. Results:")
        print(f"   Total alarms fetched: {len(alarms_df)}")

        if not alarms_df.empty:
            print(f"\n   Sample columns: {list(alarms_df.columns[:10])}")
            print(f"\n   First 3 alarms:")
            print(alarms_df[['startTime', 'type', 'message']].head(3).to_string() if 'type' in alarms_df.columns and 'message' in alarms_df.columns else alarms_df.head(3))

            # Save to CSV
            filename = f"test_alarms_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            alarms_df.to_csv(filename, index=False)
            print(f"\n   Saved to: {filename}")
        else:
            print("   No alarms found in the selected time range.")

        print("\n=== TEST COMPLETE ===")

    except Exception as e:
        print(f"\nError during alarm fetch: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_alarm_extraction()
