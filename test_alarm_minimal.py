"""
Minimal alarm test matching the exact format from working notebook
"""
import requests
import pandas as pd
from datetime import datetime

# Configuration
url_token = "https://ttappusw.insight.connect.aveva.com/Token"
url_alert = "https://ttappusw.insight.connect.aveva.com/api/Search/AlertIndex"

proxies = {
    "http": "http://127.0.0.1:9000/",
    "https": "http://127.0.0.1:9000/"
}

username = "giovanni.piva@se.com"
password = "Lapolapo79!"

print("=== MINIMAL ALARM EXTRACTION TEST ===\n")

# Step 1: Get token
print("1. Getting bearer token...")
headers_auth = {'Content-Type': 'application/x-www-form-urlencoded'}
payload_auth = f'grant_type=password&username={username}&password={password}'

try:
    response = requests.post(url_token, headers=headers_auth, data=payload_auth, proxies=proxies, timeout=10)
    response.raise_for_status()
    bearer_token = response.json()['access_token']
    print(f"   SUCCESS! Token received (length: {len(bearer_token)})\n")
except Exception as e:
    print(f"   FAILED: {e}")
    exit(1)

# Step 2: Fetch alerts using EXACT payload from notebook
print("2. Fetching alerts...")

headers = {
    "Authorization": f"Bearer {bearer_token.strip()}",
    "Content-Type": "application/json"
}

# Exact payload from the working notebook cell 8f655013
payload = {
    "AlertRulesId": None,
    "AlertTagIds": [],
    "AlertTypeIds": [],
    "AssetClassIds": [],
    "AssetIds": [],
    "AssetModelId": None,
    "AssetTagIds": [],
    "ColumnIds": [],
    "Duration": "",
    "EndTime": "2025-01-14T12:00:00.000Z",  # Today's date
    "IsAssetActive": True,
    "IsClassAndSearch": False,
    "IsPaginated": True,
    "IsTagAndSearch": False,
    "MaxAlerts": 100,  # Small number for testing
    "count": 100,
    "MaxDuration": None,
    "MinDuration": None,
    "OrganizationId": None,
    "ParentAssetId": None,
    "Priority": None,
    "QueryId": "custom",
    "SearchId": 37,
    "SearchText": "",
    "ShouldIgnoreIsActive": True,
    "ShouldIncludeInstantAlerts": False,
    "Skip": 0,
    "SortParameters": [],
    "StartTime": "2025-01-13T00:00:00.000Z",  # Last 24 hours
    "Status": None,  # All statuses
    "ThreadId": None,
    "UseFavoriteAssets": False,
    "UseV2Time": None,
    "VerificationStatus": "None",
    "VisibleFilters": ["searchText", "timeSelectEventStateId", "timeSelectEventTypeId",
                       "timeSelectAssetId", "isActive", "duration", "startTime", "endTime"]
}

try:
    print(f"   Requesting alarms from {payload['StartTime']} to {payload['EndTime']}...")
    response = requests.post(url_alert, headers=headers, json=payload, proxies=proxies, timeout=45)

    print(f"   Response status code: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        print(f"   Response type: {type(data)}")

        if isinstance(data, dict):
            alerts = data.get('results', {}).get('alerts', [])
            print(f"   Alerts found: {len(alerts)}\n")

            if alerts:
                df = pd.DataFrame(alerts)
                print(f"3. Sample data:")
                print(f"   Columns: {list(df.columns)[:10]}")
                print(f"\n   First alert:")
                if 'type' in df.columns and 'message' in df.columns and 'startTime' in df.columns:
                    print(df[['startTime', 'type', 'message']].head(1).to_string(index=False))
                else:
                    print(df.head(1).to_string(index=False))

                # Save
                filename = f"test_alarms_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                df.to_csv(filename, index=False)
                print(f"\n   Saved to: {filename}")
            else:
                print("   No alerts in response")
        else:
            print(f"   Unexpected response format: {data}")
    else:
        print(f"   ERROR: {response.text[:500]}")

except Exception as e:
    print(f"   FAILED: {e}")
    import traceback
    traceback.print_exc()

print("\n=== TEST COMPLETE ===")
