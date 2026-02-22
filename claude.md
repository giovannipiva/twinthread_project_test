# Twinthread Datapoint & Alarm Extractor - User Guide

## Overview
This enhanced script allows you to extract both **datapoints** (time-series sensor data) and **alarms** from the Twinthread platform. You can choose to extract datapoints only, alarms only, or both in parallel.

## Features
- **Flexible Extraction Modes**: Datapoints only, alarms only, or both
- **Alarm Status Filtering**: Extract all alarms, active only, or inactive only
- **Time Selection**: "Last N Hours" or specific date/time range for both datapoints and alarms
- **Frequency Selection**: Control data granularity for datapoints (1 minute, 1 hour, etc.)
- **Asset Filtering**: Hierarchical filtering by Site, Building, Data Hall, Power Center, and Asset Description
- **Property Selection**: Choose specific datapoints to extract from filtered assets
- **CSV Export**: All data saved as timestamped CSV files

## Prerequisites
- Python 3.7+
- Required packages: `asyncio`, `aiohttp`, `pandas`, `requests`
- Valid Twinthread credentials
- Proxy configured (default: http://127.0.0.1:9000/)

## Installation
```bash
cd "C:\Users\sesa461947\AppData\Roaming\npm\twinthread_project_test with CLAUDE"
pip install asyncio aiohttp pandas requests
```

## Step-by-Step Usage Guide

### 1. Run the Script
Open your terminal (PowerShell or CMD) and navigate to the folder:
```powershell
cd "C:\Users\sesa461947\AppData\Roaming\npm\twinthread_project_test with CLAUDE"
python extract_datapoints.py
```

### 2. Authentication
- Enter your **Username** (default: giovanni.piva@se.com)
- Enter your **Password**

### 3. Select Extraction Mode
Choose what to extract:
```
1. Datapoints only
2. Alarms only
3. Both datapoints and alarms
```
- **Option 1**: Extract only time-series sensor data
- **Option 2**: Extract only alarms/alerts
- **Option 3**: Extract both (runs in sequence)

---

## ALARM EXTRACTION WORKFLOW (Options 2 or 3)

### 4a. Alarm Time Selection
The script will ask:
```
--- Time Selection ---
1. Last N Hours
2. Specific Date/Time Range
Select option (1 or 2, default 1):
```

**Option 1: Last N Hours**
- Enter `1` (or press Enter)
- Enter the number of hours (e.g., `24` for last day, `168` for last week)

**Option 2: Specific Date/Time Range**
- Enter `2`
- **Start Time**: `YYYY-MM-DD HH:MM` (e.g., `2025-01-01 00:00`)
- **End Time**: `YYYY-MM-DD HH:MM` (or press Enter for "Now")

### 5a. Alarm Status Filter
Choose which alarms to extract:
```
--- Alarm Status Filter ---
1. All alarms
2. Active alarms only
3. Inactive alarms only
Select option (1, 2, or 3, default 1):
```
- **Option 1**: All alarms regardless of status
- **Option 2**: Only currently active alarms
- **Option 3**: Only inactive/resolved alarms

### 6a. Alarm Extraction
- The script fetches alarms in batches (up to 1000 per batch)
- Progress is displayed: `Batch X: Fetched Y alerts (Z new, N total)`
- Data is saved to: `alarms_YYYYMMDD_HHMMSS.csv`

**Alarm CSV Columns Include**:
- `alertId`: Unique alarm identifier
- `type`: Alarm type/category
- `message`: Alarm description
- `startTime`: When alarm was triggered
- `status`: Active/Inactive
- `priority`: Alarm priority level
- And more metadata fields...

---

## DATAPOINT EXTRACTION WORKFLOW (Options 1 or 3)

### 4b. Asset Selection
Follow the hierarchical prompts to filter assets:

**Step 1: Site Selection**
- Shows all available sites (e.g., DFW, IAD, MXP, PHX, RDU)
- Enter numbers separated by commas (e.g., `1,3,5`)
- Enter `all` to select all sites
- Press Enter to skip filtering

**Step 2-5: Continue Filtering**
- Building
- Data Hall
- Power Center
- Asset Description

Each step shows remaining asset count.

### 5b. Property Selection
- Lists all available properties from selected assets
- Select properties to extract (e.g., temperature, voltage, power)
- Example: `1,5,12` or `all`

### 6b. Datapoint Time Selection
Same as alarm time selection (Last N Hours or Specific Range).

### 7b. Frequency Selection
Control data point density:
```
--- Frequency Selection ---
1. Raw (Default, MaxPoints=5000)
2. 1 Minute
3. 15 Minutes
4. 1 Hour
5. Custom (Enter number of points)
```
- **Raw**: Maximum detail (5000 points max)
- **1 Minute**: One data point per minute
- **15 Minutes**: One data point every 15 minutes
- **1 Hour**: One data point per hour
- **Custom**: Manually specify number of points

**Tip**: For large time ranges, use higher intervals (15 min or 1 hour) to reduce file size.

### 8b. Datapoint Extraction
- Script fetches data asynchronously (50 concurrent requests)
- Progress displayed per asset/property
- Data saved to: `datapoints_YYYYMMDD_HHMMSS.csv`

**Datapoint CSV Columns**:
- `AssetId`: Asset identifier
- `AssetName`: Asset friendly name
- `PropertyId`: Property identifier
- `Property`: Property name
- `Timestamp`: UTC timestamp
- `Value`: Sensor reading

---

## Output Files

### Alarm Files: `alarms_YYYYMMDD_HHMMSS.csv`
Contains all alarm records with metadata:
- Alert identifiers and timestamps
- Alert types and messages
- Status (Active/Inactive)
- Priority levels
- Asset associations

### Datapoint Files: `datapoints_YYYYMMDD_HHMMSS.csv`
Contains time-series sensor data:
- Asset and property identifiers
- UTC timestamps
- Sensor values
- Easy to import into analysis tools (Excel, Python, R, etc.)

---

## Example Workflows

### Example 1: Extract Last 24 Hours of Active Alarms
```
Extraction Mode: 2 (Alarms only)
Time Selection: 1 (Last N Hours) → 24
Alarm Status: 2 (Active alarms only)
```
Output: `alarms_20250115_143000.csv` with active alarms from last 24 hours

### Example 2: Extract Voltage Data for Specific Power Centers
```
Extraction Mode: 1 (Datapoints only)
Asset Selection:
  - Site: DFW
  - Power Center: 1A1, 1A2
Property Selection: Voltage-related properties
Time Selection: 2 (Specific Range)
  - Start: 2025-01-10 08:00
  - End: 2025-01-10 18:00
Frequency: 3 (15 Minutes)
```
Output: `datapoints_20250115_143000.csv` with 15-minute voltage readings

### Example 3: Extract Both Alarms and Datapoints
```
Extraction Mode: 3 (Both)

ALARM EXTRACTION:
  Time: Last 168 hours (1 week)
  Status: All alarms

DATAPOINT EXTRACTION:
  Assets: All TEST site assets
  Properties: Temperature, Humidity
  Time: Last 24 hours
  Frequency: 1 Hour
```
Output: Two files:
- `alarms_20250115_143000.csv`
- `datapoints_20250115_143500.csv`

---

## Tips & Best Practices

1. **Large Time Ranges**: Use higher frequency intervals (15 min, 1 hour) to avoid huge files
2. **Filtering**: Use hierarchical filtering to narrow down assets before property discovery
3. **Active Alarms**: Use "Active alarms only" filter to focus on unresolved issues
4. **CSV Analysis**: Import CSV files into Excel, Pandas, or BI tools for analysis
5. **Batch Processing**: Extract different time periods separately for better manageability

---

## Troubleshooting

**Problem**: "No assets found"
- Check credentials
- Verify proxy settings
- Ensure organization access permissions

**Problem**: "No properties found"
- Selected assets may not have associated properties
- Try broader asset selection

**Problem**: "No data found for selected range"
- Time range may be outside of data availability
- Try recent time periods (last 24 hours)

**Problem**: Authentication fails
- Verify username and password
- Check network/proxy connectivity

---

## Related Files

- `extract_datapoints.py`: Main script (this is what you run)
- `alerts and labeled events_WORKING_Rev.03.ipynb`: Advanced Jupyter notebook for alarm analysis with visualizations
- `claude.md`: This documentation file

---

## Technical Details

**API Endpoints Used**:
- `/Token`: Authentication
- `/Organization/ListAssets`: Asset discovery
- `/Asset/PropertyData`: Property metadata
- `/Asset/TrendData`: Time-series datapoints
- `/Search/AlertIndex`: Alarm/alert search

**Async Performance**:
- Datapoints: 50 concurrent requests
- Alarms: Paginated batches of 1000

**Time Format**: All times stored as UTC
**Date Format**: ISO 8601 (YYYY-MM-DDTHH:MM:SS.fffZ)

---

## Support

For issues or questions:
1. Check this documentation
2. Review example workflows above
3. Contact system administrator for access issues

---

**Version**: 2.0
**Last Updated**: 2025-01-15
**Enhanced By**: Claude (Anthropic)
