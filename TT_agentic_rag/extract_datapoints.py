import asyncio
import aiohttp
import pandas as pd
import requests
import getpass
import sys
import re
from datetime import datetime, timedelta

# --- CONFIGURATION ---
URL_TOKEN = "https://ttappusw.insight.connect.aveva.com/Token"
URL_ASSET_LIST = "https://ttappusw.insight.connect.aveva.com/api/Organization/ListAssets"
URL_PROPERTY_DATA = "https://ttappusw.insight.connect.aveva.com/api/Asset/PropertyData"
URL_TREND_DATA = "https://ttappusw.insight.connect.aveva.com/api/Asset/TrendData"
URL_ALERT_INDEX = "https://ttappusw.insight.connect.aveva.com/api/Search/AlertIndex"

# Proxy settings (as per your environment)
PROXIES = {
    "http": "http://127.0.0.1:9000/",
    "https": "http://127.0.0.1:9000/"
}

# --- AUTHENTICATION ---

def get_bearer_token(username, password):
    print("Authenticating...")
    headers = {'Content-Type': 'application/x-www-form-urlencoded'}
    payload = f'grant_type=password&username={username}&password={password}'
    
    try:
        response = requests.post(URL_TOKEN, headers=headers, data=payload, proxies=PROXIES, timeout=10)
        response.raise_for_status()
        return response.json()['access_token']
    except Exception as e:
        print(f"Authentication failed: {e}")
        return None

# --- DISCOVERY ---

def extract_asset_fields(asset):
    """
    Parses asset fields (Site, Building, DataHall, PowerCenter) from friendlyId
    using the logic provided by the user.
    """
    friendly_id = asset.get('friendlyId', '')
    parts = friendly_id.split('-')
    
    # Default values
    site = parts[0] if len(parts) > 0 else None
    building = parts[1] if len(parts) > 1 else None
    datahall = None
    powercenter = None
    
    # Extract DataHall and PowerCenter from the third segment
    if len(parts) >= 3:
        third_part = parts[2]
        # Regex from user snippet: matches digits followed by letters
        match = re.match(r'^(\d*)([A-Za-z].*)$', third_part)
        if match:
            datahall = match.group(1) or None
            powercenter = match.group(2) or None
        else:
            datahall = third_part
            
    return {
        'Site': site,
        'Building': building,
        'DataHall': datahall,
        'PowerCenter': powercenter,
        'friendlyId': friendly_id,
        'assetId': asset.get('assetId'),
        'description': asset.get('description')
    }

def fetch_assets(token):
    print("Fetching assets (scanning organizations 1-10)...")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    all_assets = []
    
    for org_id in range(1, 11):
        try:
            response = requests.post(
                URL_ASSET_LIST,
                headers=headers,
                json={"organizationID": org_id},
                proxies=PROXIES,
                timeout=10
            )
            if response.status_code == 200:
                assets = response.json()
                if isinstance(assets, list):
                    for a in assets:
                        # Parse fields immediately
                        parsed = extract_asset_fields(a)
                        parsed['organizationID'] = org_id
                        all_assets.append(parsed)
        except Exception:
            continue
            
    return pd.DataFrame(all_assets)

async def fetch_properties_for_asset(session, asset_id, friendly_id, token):
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    try:
        async with session.post(
            URL_PROPERTY_DATA,
            json={"AssetId": str(asset_id)},
            headers=headers,
            proxy=PROXIES['http']
        ) as resp:
            if resp.status == 200:
                data = await resp.json()
                if isinstance(data, dict): data = [data]
                for item in data:
                    item['assetId'] = asset_id
                    item['friendlyId'] = friendly_id
                return data
    except Exception:
        pass
    return []

async def get_all_properties(assets_df, token):
    print(f"Fetching properties for {len(assets_df)} assets...")
    async with aiohttp.ClientSession() as session:
        tasks = []
        for _, row in assets_df.iterrows():
            tasks.append(fetch_properties_for_asset(session, row['assetId'], row['friendlyId'], token))
        
        results = await asyncio.gather(*tasks)
        flat_results = [item for sublist in results for item in sublist if item]
        return pd.DataFrame(flat_results)

# --- EXTRACTION ---

def get_frequency(start_time, end_time):
    """
    Prompts user for frequency selection and calculates MaxPoints.
    """
    print("\n--- Frequency Selection ---")
    print("1. Raw (Default, MaxPoints=5000)")
    print("2. 1 Minute")
    print("3. 15 Minutes")
    print("4. 1 Hour")
    print("5. Custom (Enter number of points)")
    
    choice = input("Select option (1-5, default 1): ").strip() or "1"
    
    total_seconds = (end_time - start_time).total_seconds()
    
    if choice == '2': # 1 Minute
        interval = 60
        max_points = int(total_seconds / interval)
    elif choice == '3': # 15 Minutes
        interval = 15 * 60
        max_points = int(total_seconds / interval)
    elif choice == '4': # 1 Hour
        interval = 60 * 60
        max_points = int(total_seconds / interval)
    elif choice == '5': # Custom
        try:
            max_points = int(input("Enter desired number of points: ").strip())
        except ValueError:
            print("Invalid number. Defaulting to 5000.")
            max_points = 5000
    else: # Raw or Invalid
        max_points = 5000
        
    # Ensure at least 1 point
    max_points = max(1, max_points)
    
    print(f"Calculated MaxPoints: {max_points}")
    return max_points

async def fetch_trend_data(session, asset_id, property_id, start_time, end_time, token, sem, max_points):
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {
        "StartTime": start_time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "EndTime": end_time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "PropertyList": [int(property_id)],
        "MaxPoints": max_points, 
        "SummaryType": 1 
    }
    
    async with sem:
        try:
            async with session.post(URL_TREND_DATA, json=payload, headers=headers, proxy=PROXIES['http']) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    if isinstance(data, list) and data:
                        points = data[0].get('Values', [])
                        print(f"  -> {asset_id}/{property_id}: Returned {len(points)} points")
                        return data[0]
        except Exception as e:
            print(f"Error fetching {asset_id}/{property_id}: {e}")
    return None

async def run_extraction(target_props, start_time, end_time, token, max_points):
    sem = asyncio.Semaphore(50)
    async with aiohttp.ClientSession() as session:
        tasks = []
        print(f"Starting extraction for {len(target_props)} properties...")
        
        for _, prop in target_props.iterrows():
            task = fetch_trend_data(
                session, 
                prop['assetId'], 
                prop['propertyId'], 
                start_time, 
                end_time, 
                token, 
                sem,
                max_points
            )
            tasks.append(task)
            
        results = await asyncio.gather(*tasks)
        
        all_records = []
        for i, series in enumerate(results):
            if series:
                prop = target_props.iloc[i]
                timestamps = series.get('Timestamps', [])
                values = series.get('Values', [])
                for t, v in zip(timestamps, values):
                    all_records.append({
                        'AssetId': prop['assetId'],
                        'AssetName': prop['friendlyId'],
                        'PropertyId': prop['propertyId'],
                        'Property': prop['name'],
                        'Timestamp': t,
                        'Value': v
                    })
        return pd.DataFrame(all_records)

# --- CLI HELPERS ---

# --- CLI HELPERS ---

def select_from_list(items, display_key, prompt):
    """
    Helper to select items from a list.
    If items is empty, returns empty list.
    """
    # Filter out None/NaN
    clean_items = sorted(list(set([i for i in items if i and str(i) != 'nan'])))
    
    if not clean_items:
        print(f"\n--- {prompt} ---")
        print("(No options available)")
        return []

    print(f"\n--- {prompt} ---")
    for i, item in enumerate(clean_items):
        print(f"{i + 1}. {item}")
    
    selection = input(f"Select (comma-separated numbers, 'all', or enter to skip): ")
    
    if not selection.strip():
        return []
        
    if selection.lower() == 'all':
        return clean_items
    
    selected_items = []
    try:
        indices = [int(x.strip()) - 1 for x in selection.split(',')]
        for i in indices:
            if 0 <= i < len(clean_items):
                selected_items.append(clean_items[i])
    except:
        print("Invalid selection.")
    
    return selected_items

def get_time_range():
    """
    Prompts user for time range selection:
    1. Last N Hours (relative)
    2. Specific Date/Time Range (absolute)
    """
    print("\n--- Time Selection ---")
    print("1. Last N Hours")
    print("2. Specific Date/Time Range")

    choice = input("Select option (1 or 2, default 1): ").strip() or "1"

    end_time = datetime.utcnow()

    if choice == '2':
        # Specific Range
        print("\nFormat: YYYY-MM-DD HH:MM (24-hour clock)")
        start_str = input("Enter Start Time: ").strip()
        end_str = input("Enter End Time [default: Now]: ").strip()

        try:
            start_time = datetime.strptime(start_str, "%Y-%m-%d %H:%M")
            if end_str:
                end_time = datetime.strptime(end_str, "%Y-%m-%d %H:%M")
        except ValueError:
            print("Invalid format. Defaulting to last 24 hours.")
            start_time = end_time - timedelta(hours=24)
    else:
        # Last N Hours
        hours_str = input("Enter hours (e.g., 0.5, 24) [default: 1]: ").strip() or "1"
        try:
            hours = float(hours_str)
        except ValueError:
            print("Invalid number. Using 1 hour.")
            hours = 1.0
        start_time = end_time - timedelta(hours=hours)

    return start_time, end_time

# --- ALARM EXTRACTION ---

async def fetch_alerts_paginated(start_time, end_time, token, status_filter=None, max_alerts=76000, use_proxy=True):
    """
    Fetch alerts from the API with pagination support.
    status_filter: None (all), "Active", or "Inactive"
    """
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    all_alerts = []
    alert_ids_seen = set()
    current_end_time = end_time.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    current_start_time = start_time.strftime("%Y-%m-%dT%H:%M:%S.%fZ")

    print(f"Fetching alerts from {current_start_time} to {current_end_time}...")

    batch_count = 0
    while len(all_alerts) < max_alerts:
        batch_count += 1

        # Prepare status parameter
        status_param = None
        if status_filter == "Active":
            status_param = "Active"
        elif status_filter == "Inactive":
            status_param = "Inactive"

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
            "EndTime": current_end_time,
            "IsAssetActive": True,
            "IsClassAndSearch": False,
            "IsPaginated": True,
            "IsTagAndSearch": False,
            "MaxAlerts": 1000,
            "count": 1000,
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
            "StartTime": current_start_time,
            "Status": status_param,
            "ThreadId": None,
            "UseFavoriteAssets": False,
            "UseV2Time": None,
            "VerificationStatus": "None",
            "VisibleFilters": ["searchText", "timeSelectEventStateId", "timeSelectEventTypeId",
                               "timeSelectAssetId", "isActive", "duration", "startTime", "endTime"]
        }

        try:
            response = requests.post(
                URL_ALERT_INDEX,
                headers=headers,
                json=payload,
                proxies=PROXIES if use_proxy else None,
                timeout=45
            )

            if response.status_code != 200:
                print(f"Error: API returned status {response.status_code}")
                break

            data = response.json()
            alerts = data.get('results', {}).get('alerts', []) if isinstance(data, dict) else []

            if not alerts:
                print(f"No more alerts to fetch (batch {batch_count})")
                break

            # Filter duplicates
            batch_new = 0
            for alert in alerts:
                aid = alert.get('alertId') or alert.get('id')
                if not aid or aid in alert_ids_seen:
                    continue
                alert_ids_seen.add(aid)
                all_alerts.append(alert)
                batch_new += 1

            print(f"Batch {batch_count}: Fetched {len(alerts)} alerts ({batch_new} new, {len(all_alerts)} total)")

            if len(alerts) < 1000 or len(all_alerts) >= max_alerts:
                break

            # Calculate next time window
            alert_times = []
            for a in alerts:
                start_time_str = a.get('startTime') or a.get('Timestamp')
                if start_time_str:
                    try:
                        dt = datetime.strptime(start_time_str, "%Y-%m-%dT%H:%M:%S.%fZ")
                        alert_times.append(dt)
                    except ValueError:
                        try:
                            dt = datetime.strptime(start_time_str, "%Y-%m-%dT%H:%M:%SZ")
                            alert_times.append(dt)
                        except ValueError:
                            continue

            if not alert_times:
                print("No parseable timestamps in batch. Stopping.")
                break

            oldest_time = min(alert_times)
            prev_end = current_end_time
            current_end_time = (oldest_time - timedelta(microseconds=1)).strftime("%Y-%m-%dT%H:%M:%S.%fZ")

            if current_end_time == prev_end:
                print("End time did not shift. Stopping.")
                break

        except Exception as e:
            print(f"Error during alert fetch: {e}")
            break

    return pd.DataFrame(all_alerts)

# --- MAIN ---

def main():
    # 1. Authentication
    print("\n=== TWINTHREAD DATA EXTRACTOR ===\n")
    username = input("Username (default: giovanni.piva@se.com): ") or "giovanni.piva@se.com"
    password = getpass.getpass("Password: ")

    token = get_bearer_token(username, password)
    if not token:
        return

    # 1.5 Choose extraction mode
    print("\n--- Extraction Mode ---")
    print("1. Datapoints only")
    print("2. Alarms only")
    print("3. Both datapoints and alarms")

    mode_choice = input("Select option (1, 2, or 3, default 1): ").strip() or "1"

    # Windows async loop fix
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    # === ALARM EXTRACTION ===
    if mode_choice in ['2', '3']:
        print("\n=== ALARM EXTRACTION ===")

        # Time range for alarms
        print("\nSelect time range for alarms:")
        alarm_start_time, alarm_end_time = get_time_range()

        # Status filter
        print("\n--- Alarm Status Filter ---")
        print("1. All alarms")
        print("2. Active alarms only")
        print("3. Inactive alarms only")

        status_choice = input("Select option (1, 2, or 3, default 1): ").strip() or "1"

        status_filter = None
        if status_choice == '2':
            status_filter = "Active"
        elif status_choice == '3':
            status_filter = "Inactive"

        print(f"\nFetching alarms from {alarm_start_time} to {alarm_end_time} (UTC)...")

        # Fetch alarms
        alarms_df = asyncio.run(fetch_alerts_paginated(alarm_start_time, alarm_end_time, token, status_filter))

        if not alarms_df.empty:
            alarm_filename = f"alarms_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            alarms_df.to_csv(alarm_filename, index=False)
            print(f"\nSUCCESS! {len(alarms_df)} alarms saved to {alarm_filename}")
        else:
            print("\nNo alarms found for the selected range.")

        if mode_choice == '2':
            return

    # === DATAPOINT EXTRACTION ===
    if mode_choice in ['1', '3']:
        print("\n=== DATAPOINT EXTRACTION ===")

        # 2. Asset Discovery
        assets_df = fetch_assets(token)
        if assets_df.empty:
            print("No assets found.")
            return

        print(f"\nTotal Assets Found: {len(assets_df)}")

        # 3. Hierarchical Filtering

        # Level 1: Site
        sites = assets_df['Site'].unique().tolist()
        selected_sites = select_from_list(sites, None, "Select Sites")
        if selected_sites:
            assets_df = assets_df[assets_df['Site'].isin(selected_sites)]
            print(f"-> {len(assets_df)} assets remaining.")

        # Level 2: Building
        buildings = assets_df['Building'].unique().tolist()
        selected_buildings = select_from_list(buildings, None, "Select Buildings")
        if selected_buildings:
            assets_df = assets_df[assets_df['Building'].isin(selected_buildings)]
            print(f"-> {len(assets_df)} assets remaining.")

        # Level 3: Data Hall
        datahalls = assets_df['DataHall'].unique().tolist()
        selected_dh = select_from_list(datahalls, None, "Select Data Halls")
        if selected_dh:
            assets_df = assets_df[assets_df['DataHall'].isin(selected_dh)]
            print(f"-> {len(assets_df)} assets remaining.")

        # Level 4: Power Center
        powercenters = assets_df['PowerCenter'].unique().tolist()
        selected_pc = select_from_list(powercenters, None, "Select Power Centers")
        if selected_pc:
            assets_df = assets_df[assets_df['PowerCenter'].isin(selected_pc)]
            print(f"-> {len(assets_df)} assets remaining.")

        # Level 5: Asset Description
        descriptions = assets_df['description'].unique().tolist()
        selected_desc = select_from_list(descriptions, None, "Select Asset Descriptions")
        if selected_desc:
            assets_df = assets_df[assets_df['description'].isin(selected_desc)]
            print(f"-> {len(assets_df)} assets remaining.")

        if assets_df.empty:
            print("No assets match your selection.")
            return

        # 4. Property Discovery
        print(f"\nFetching properties for {len(assets_df)} selected assets...")

        props_df = asyncio.run(get_all_properties(assets_df, token))

        if props_df.empty:
            print("No properties found.")
            return

        # 5. Property Name Filtering
        prop_names = props_df['name'].unique().tolist()
        selected_prop_names = select_from_list(prop_names, None, "Select Properties to Extract")

        if not selected_prop_names:
            print("No properties selected. Exiting.")
            return

        target_props = props_df[props_df['name'].isin(selected_prop_names)]
        print(f"Targeting {len(target_props)} datapoints.")

        # 6. Time Range
        print("\nSelect time range for datapoints:")
        start_time, end_time = get_time_range()
        print(f"Extracting data from {start_time} to {end_time} (UTC)...")

        # 7. Frequency Selection
        max_points = get_frequency(start_time, end_time)

        # 8. Extraction
        df = asyncio.run(run_extraction(target_props, start_time, end_time, token, max_points))

        if not df.empty:
            filename = f"datapoints_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            df.to_csv(filename, index=False)
            print(f"\nSUCCESS! Data saved to {filename}")
        else:
            print("\nNo data found for the selected range.")

if __name__ == "__main__":
    main()
