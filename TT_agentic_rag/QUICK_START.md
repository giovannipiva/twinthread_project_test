# Quick Start Guide - Enhanced Twinthread Extractor

## Run the Script
```bash
cd "C:\Users\sesa461947\AppData\Roaming\npm\twinthread_project_test with CLAUDE"
python extract_datapoints.py
```

## Quick Examples

### Example 1: Extract Active Alarms (Last 24 Hours)
```
Username: giovanni.piva@se.com
Password: ********

Extraction Mode: 2 (Alarms only)
Time Selection: 1 (Last N Hours)
Hours: 24
Alarm Status: 2 (Active only)

→ Output: alarms_YYYYMMDD_HHMMSS.csv
```

### Example 2: Extract Datapoints Only
```
Username: giovanni.piva@se.com
Password: ********

Extraction Mode: 1 (Datapoints only)
[Follow existing datapoint workflow]

→ Output: datapoints_YYYYMMDD_HHMMSS.csv
```

### Example 3: Extract Both
```
Username: giovanni.piva@se.com
Password: ********

Extraction Mode: 3 (Both)

--- ALARM SECTION ---
Time: Last 168 hours (1 week)
Status: All alarms

--- DATAPOINT SECTION ---
[Follow asset/property selection]

→ Output: alarms_*.csv + datapoints_*.csv
```

## What's New?

### ✓ Alarm Extraction
- Extract alarms with status filtering (Active/Inactive/All)
- Flexible time selection (Last N hours or specific range)
- Paginated fetching for large datasets
- 48 data columns including priority, status, timestamps

### ✓ Three Extraction Modes
1. **Datapoints only** - Original functionality
2. **Alarms only** - New alarm extraction
3. **Both** - Sequential extraction of alarms and datapoints

### ✓ CSV Output
- **Alarms CSV**: alertId, type, message, startTime, priority, isActive, etc.
- **Datapoints CSV**: AssetId, Property, Timestamp, Value (unchanged)

## Common Alarm Filters

| Filter | Description | Use Case |
|--------|-------------|----------|
| Active only | Currently active alarms | Urgent issues |
| Inactive only | Resolved alarms | Historical analysis |
| All alarms | Both active and inactive | Complete audit |

## Time Selection Tips

| Period | Hours | Use For |
|--------|-------|---------|
| Last hour | 1 | Recent issues |
| Last day | 24 | Daily report |
| Last week | 168 | Weekly analysis |
| Last month | 720 | Monthly trends |

## Output File Columns

### Alarms CSV (48 columns)
Key columns:
- `alertId`: Unique identifier
- `type`: Alarm category (e.g., "HVAC Temperature High")
- `message`: Full alarm message with asset info
- `startTime`: When alarm triggered
- `priority`: 1 (High), 2 (Medium), 3 (Low)
- `isActive`: True/False
- `isOpen`: True/False
- `isClosed`: True/False
- `assetId`: Associated asset
- `organization`: Site/location

### Datapoints CSV (6 columns)
- `AssetId`: Asset identifier
- `AssetName`: Friendly name
- `PropertyId`: Property identifier
- `Property`: Property name
- `Timestamp`: UTC timestamp
- `Value`: Sensor reading

## Troubleshooting

**Problem**: "Authentication failed"
→ Check username and password

**Problem**: "No alarms found"
→ Try broader time range (e.g., last 7 days)

**Problem**: API 500 error
→ Check date range is in the past (not future dates)

**Problem**: Script hangs
→ Press Ctrl+C, check proxy settings

## Need Help?

1. Read full guide: `claude.md`
2. Technical details: `IMPLEMENTATION_SUMMARY.md`
3. Test alarm extraction: `python test_alarm_minimal.py`

## Files Created by Script

```
Your folder/
├── alarms_YYYYMMDD_HHMMSS.csv      ← Alarm data
├── datapoints_YYYYMMDD_HHMMSS.csv  ← Sensor data
```

Import these CSVs into:
- Excel/Google Sheets
- Python (pandas)
- R (read.csv)
- Power BI / Tableau
- Any data analysis tool

---

**Ready to use!** Just run `python extract_datapoints.py`
