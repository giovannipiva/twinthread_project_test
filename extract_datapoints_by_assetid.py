"""
Extract Datapoints for a Specific AssetId
Based on the Compass Agent logic from your colleague
"""
import requests
import pandas as pd
from datetime import datetime, timedelta
import json

# Configuration
URL_TOKEN = "https://ttappusw.insight.connect.aveva.com/Token"
URL_PROPERTY_DATA = "https://ttappusw.insight.connect.aveva.com/api/Asset/PropertyData"
URL_TREND_DATA = "https://ttappusw.insight.connect.aveva.com/api/Asset/TrendData"

PROXIES = {
    "http": "http://127.0.0.1:9000/",
    "https": "http://127.0.0.1:9000/"
}


def get_bearer_token(username, password):
    """Authenticate and get bearer token"""
    headers = {'Content-Type': 'application/x-www-form-urlencoded'}
    payload = f'grant_type=password&username={username}&password={password}'

    try:
        response = requests.post(URL_TOKEN, headers=headers, data=payload, proxies=PROXIES, timeout=10)
        response.raise_for_status()
        token = response.json()['access_token']
        print(f"[OK] Authentication successful")
        return token
    except Exception as e:
        print(f"[ERROR] Authentication failed: {e}")
        return None


def get_asset_properties(asset_id, token):
    """
    Get all properties (sensors) for a given assetId
    Returns: DataFrame with propertyId, name, description, units, etc.
    """
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    payload = {"AssetId": str(asset_id)}

    try:
        response = requests.post(URL_PROPERTY_DATA, headers=headers, json=payload, proxies=PROXIES, timeout=30)
        response.raise_for_status()

        data = response.json()

        if isinstance(data, list):
            df = pd.DataFrame(data)
        elif isinstance(data, dict):
            df = pd.DataFrame([data])
        else:
            print(f"[ERROR] Unexpected response format")
            return pd.DataFrame()

        print(f"[OK] Found {len(df)} properties for AssetId {asset_id}")
        return df

    except Exception as e:
        print(f"[ERROR] Error fetching properties: {e}")
        return pd.DataFrame()


def get_trend_data(property_ids, start_time, end_time, token, max_points=500):
    """
    Get time series data for given property IDs

    Args:
        property_ids: List of property IDs [335602, 335603, ...]
        start_time: datetime object
        end_time: datetime object
        token: Bearer token
        max_points: Maximum data points to return

    Returns: List of dicts with Timestamps and Values
    """
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    payload = {
        "PropertyList": property_ids,
        "StartTime": start_time.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        "EndTime": end_time.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        "MaxPoints": max_points,
        "SummaryType": 1
    }

    try:
        response = requests.post(URL_TREND_DATA, headers=headers, json=payload, proxies=PROXIES, timeout=60)
        response.raise_for_status()

        data = response.json()

        # API returns list of results (one per property)
        if not isinstance(data, list):
            data = [data]

        print(f"[OK] Retrieved trend data for {len(data)} properties")
        return data

    except Exception as e:
        print(f"[ERROR] Error fetching trend data: {e}")
        return []


def extract_assetid_from_pathids(pathids_string):
    """
    Extract assetId from pathIds string
    Example: "1 > 2 > 3 > 6504 > 92870" → returns 6504 (second-to-last element)
    """
    try:
        parts = pathids_string.split(">")
        parts = [p.strip() for p in parts]
        asset_id = parts[-2]  # Second-to-last element
        return int(asset_id)
    except Exception as e:
        print(f"[ERROR] Error extracting assetId from pathIds: {e}")
        return None


def trend_data_to_dataframe(trend_results, properties_df):
    """
    Convert trend data results to a flat DataFrame

    Args:
        trend_results: List of trend data (from get_trend_data)
        properties_df: DataFrame with property metadata

    Returns: DataFrame with columns [PropertyId, PropertyName, Timestamp, Value]
    """
    all_rows = []

    for result in trend_results:
        if 'Timestamps' not in result or 'Values' not in result:
            continue

        prop_id = result.get('PropertyId')
        timestamps = result.get('Timestamps', [])
        values = result.get('Values', [])

        # Get property metadata
        prop_info = properties_df[properties_df['propertyId'] == prop_id]
        prop_name = prop_info['name'].iloc[0] if not prop_info.empty else f"Property_{prop_id}"
        prop_desc = prop_info['description'].iloc[0] if not prop_info.empty else ""
        units = prop_info['units'].iloc[0] if not prop_info.empty else ""

        # Create rows
        for ts, val in zip(timestamps, values):
            all_rows.append({
                'PropertyId': prop_id,
                'PropertyName': prop_name,
                'Description': prop_desc,
                'Timestamp': ts,
                'Value': val,
                'Units': units
            })

    df = pd.DataFrame(all_rows)

    # Convert timestamps to datetime
    if not df.empty and 'Timestamp' in df.columns:
        df['Timestamp'] = pd.to_datetime(df['Timestamp'])

    return df


# === MAIN FUNCTION ===

def extract_datapoints_for_asset(asset_id, start_time, end_time, property_filter=None, max_points=500):
    """
    Main function to extract datapoints for a specific asset

    Args:
        asset_id: The asset ID (e.g., 6504)
        start_time: datetime object (e.g., alarm time - 1 hour)
        end_time: datetime object (e.g., alarm time + 1 hour)
        property_filter: Optional list of property names to filter (e.g., ['Temperature', 'Current'])
        max_points: Maximum data points per property

    Returns: DataFrame with time series data
    """
    print(f"\n=== Extracting Datapoints for AssetId {asset_id} ===\n")

    # 1. Authenticate
    username = "giovanni.piva@se.com"
    password = "Lapolapo79!"
    token = get_bearer_token(username, password)

    if not token:
        return pd.DataFrame()

    # 2. Get all properties for this asset
    print(f"\n1. Fetching properties for AssetId {asset_id}...")
    properties_df = get_asset_properties(asset_id, token)

    if properties_df.empty:
        print("No properties found for this asset.")
        return pd.DataFrame()

    # Display available properties
    print(f"\nAvailable properties:")
    if 'name' in properties_df.columns and 'propertyId' in properties_df.columns:
        for idx, row in properties_df[['propertyId', 'name', 'description']].iterrows():
            print(f"  - {row['propertyId']}: {row['name']} ({row['description']})")

    # 3. Filter properties if requested
    if property_filter:
        properties_df = properties_df[properties_df['name'].str.contains('|'.join(property_filter), case=False, na=False)]
        print(f"\n[OK] Filtered to {len(properties_df)} properties matching: {property_filter}")

    if properties_df.empty:
        print("No properties match the filter.")
        return pd.DataFrame()

    # 4. Get property IDs
    property_ids = properties_df['propertyId'].tolist()

    # 5. Fetch trend data
    print(f"\n2. Fetching trend data for {len(property_ids)} properties...")
    print(f"   Time range: {start_time} to {end_time}")

    trend_results = get_trend_data(property_ids, start_time, end_time, token, max_points)

    if not trend_results:
        print("No trend data returned.")
        return pd.DataFrame()

    # 6. Convert to DataFrame
    print(f"\n3. Converting to DataFrame...")
    df = trend_data_to_dataframe(trend_results, properties_df)

    print(f"\n[OK] SUCCESS! Retrieved {len(df)} datapoints")
    print(f"\nSample data:")
    print(df.head(10))

    return df


# === EXAMPLE USAGE ===

if __name__ == "__main__":
    # Example 1: Extract datapoints for a specific asset around an alarm time
    print("\n" + "="*70)
    print("EXAMPLE 1: Extract datapoints for AssetId 6504")
    print("="*70)

    asset_id = 6504  # Example: DFW-1-1A1-Cont-HVAC

    # Time window: alarm time ± 1 hour
    alarm_time = datetime(2025, 1, 14, 12, 0, 0)
    start_time = alarm_time - timedelta(hours=1)
    end_time = alarm_time + timedelta(hours=1)

    # Extract all datapoints
    df = extract_datapoints_for_asset(
        asset_id=asset_id,
        start_time=start_time,
        end_time=end_time,
        property_filter=None,  # Get all properties
        max_points=500
    )

    # Save to CSV
    if not df.empty:
        filename = f"datapoints_asset_{asset_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df.to_csv(filename, index=False)
        print(f"\n[OK] Data saved to: {filename}")

    # Example 2: Filter specific properties (e.g., temperature-related)
    print("\n" + "="*70)
    print("EXAMPLE 2: Extract only temperature-related properties")
    print("="*70)

    df_filtered = extract_datapoints_for_asset(
        asset_id=asset_id,
        start_time=start_time,
        end_time=end_time,
        property_filter=['Temp', 'Temperature'],  # Filter by name
        max_points=500
    )

    if not df_filtered.empty:
        filename = f"datapoints_asset_{asset_id}_temp_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df_filtered.to_csv(filename, index=False)
        print(f"\n[OK] Filtered data saved to: {filename}")
