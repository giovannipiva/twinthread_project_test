import asyncio
import aiohttp
import requests
import getpass
import pandas as pd
from datetime import datetime, timedelta

# --- CONFIGURATION ---
URL_TOKEN = "https://ttappusw.insight.connect.aveva.com/Token"
URL_ASSET_LIST = "https://ttappusw.insight.connect.aveva.com/api/Organization/ListAssets"
URL_PROPERTY_DATA = "https://ttappusw.insight.connect.aveva.com/api/Asset/PropertyData"
URL_TREND_DATA = "https://ttappusw.insight.connect.aveva.com/api/Asset/TrendData"

PROXIES = {
    "http": "http://127.0.0.1:9000/",
    "https": "http://127.0.0.1:9000/"
}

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

async def fetch_test_data(session, asset_id, property_id, start_time, end_time, token, summary_type, max_points):
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {
        "StartTime": start_time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "EndTime": end_time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "PropertyList": [int(property_id)],
        "MaxPoints": max_points, 
        "SummaryType": summary_type 
    }
    
    try:
        async with session.post(URL_TREND_DATA, json=payload, headers=headers, proxy=PROXIES['http']) as resp:
            if resp.status == 200:
                data = await resp.json()
                if isinstance(data, list) and data:
                    return len(data[0].get('Values', []))
    except Exception as e:
        print(f"Error: {e}")
    return 0

# --- DISCOVERY & SELECTION ---

def extract_asset_fields(asset):
    friendly_id = asset.get('friendlyId', '')
    parts = friendly_id.split('-')
    site = parts[0] if len(parts) > 0 else None
    building = parts[1] if len(parts) > 1 else None
    datahall = None
    powercenter = None
    if len(parts) >= 3:
        third_part = parts[2]
        import re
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

def select_from_list(items, display_key, prompt):
    clean_items = sorted(list(set([i for i in items if i and str(i) != 'nan'])))
    if not clean_items: return []
    print(f"\n--- {prompt} ---")
    for i, item in enumerate(clean_items):
        print(f"{i + 1}. {item}")
    selection = input(f"Select (comma-separated numbers, 'all', or enter to skip): ")
    if not selection.strip(): return []
    if selection.lower() == 'all': return clean_items
    selected_items = []
    try:
        indices = [int(x.strip()) - 1 for x in selection.split(',')]
        for i in indices:
            if 0 <= i < len(clean_items):
                selected_items.append(clean_items[i])
    except: pass
    return selected_items

async def main():
    print("\n=== DEBUG FREQUENCY SELECTION ===\n")
    username = input("Username (default: giovanni.piva@se.com): ") or "giovanni.piva@se.com"
    password = getpass.getpass("Password: ")
    
    token = get_bearer_token(username, password)
    if not token: return

    # 1. Fetch Assets
    print("Fetching assets...")
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    all_assets = []
    for org_id in range(1, 11):
        try:
            resp = requests.post(URL_ASSET_LIST, headers=headers, json={"organizationID": org_id}, proxies=PROXIES, timeout=5)
            if resp.status_code == 200:
                assets = resp.json()
                if isinstance(assets, list):
                    for a in assets:
                        parsed = extract_asset_fields(a)
                        parsed['organizationID'] = org_id
                        all_assets.append(parsed)
        except: continue
    
    assets_df = pd.DataFrame(all_assets)
    if assets_df.empty:
        print("No assets found.")
        return

    # 2. Interactive Selection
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
        print("No assets match selection.")
        return
        
    # Select first asset from filtered list
    asset_id = assets_df.iloc[0]['assetId']
    print(f"\nSelected Asset: {assets_df.iloc[0]['friendlyId']} ({asset_id})")

    # 3. Fetch Properties
    print("Fetching properties...")
    prop_id = None
    try:
        resp = requests.post(URL_PROPERTY_DATA, json={"AssetId": str(asset_id)}, headers=headers, proxies=PROXIES)
        if resp.status_code == 200:
            props = resp.json()
            if isinstance(props, dict): props = [props] # Handle single dict response
            
            if props:
                # Let user select property
                prop_names = [p.get('name', 'Unknown') for p in props]
                print("\n--- Select Property for Test ---")
                for i, p in enumerate(prop_names):
                    print(f"{i+1}. {p}")
                sel = input("Select property number (default 1): ").strip()
                idx = int(sel) - 1 if sel.isdigit() else 0
                if 0 <= idx < len(props):
                    selected_prop = props[idx]
                    # Try different keys for ID
                    prop_id = selected_prop.get('propertyId') or selected_prop.get('Id') or selected_prop.get('id')
                    
                    if prop_id:
                        print(f"Selected Property: {selected_prop.get('name')} ({prop_id})")
                    else:
                        print(f"Error: Could not find ID for property. Available keys: {list(selected_prop.keys())}")
                        return
    except Exception as e:
        print(f"Error fetching properties: {e}")
        
    if not prop_id:
        print("No properties found.")
        return
    
    # Test Parameters
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(hours=1)
    max_points = 60 # Target: 1 point per minute for 1 hour
    
    print(f"\nTime Range: 1 Hour")
    print(f"Target MaxPoints: {max_points}")
    print("-" * 30)
    print(f"{'SummaryType':<15} | {'Points Returned':<15}")
    print("-" * 30)
    
    async with aiohttp.ClientSession() as session:
        for st in range(6): # Test 0 to 5
            count = await fetch_test_data(session, asset_id, prop_id, start_time, end_time, token, st, max_points)
            print(f"{st:<15} | {count:<15}")

if __name__ == "__main__":
    asyncio.run(main())
