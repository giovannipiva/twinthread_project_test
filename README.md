# Twinthread Alarm & Datapoint Extractor

## 🎯 Overview

This project provides tools to extract **alarms** and **datapoints** from the Twinthread platform, specifically designed for HVAC alarm analysis with time-series sensor data.

---

## 🚀 Quick Start

### For N8N Users
1. Open N8N
2. Import `N8N_Flow2_Corrected.json`
3. Read `N8N_FLOW2_SETUP_GUIDE.md`
4. Execute workflow

### For Python Users
```bash
cd "C:\Users\sesa461947\AppData\Roaming\npm\twinthread_project_test with CLAUDE"
python extract_datapoints.py  # For datapoints + alarms
python extract_datapoints_by_assetid.py  # For specific asset
```

---

## 📁 Project Structure

```
twinthread_project_test with CLAUDE/
│
├── 📊 MAIN TOOLS
│   ├── extract_datapoints.py           # Main extractor (alarms + datapoints)
│   ├── extract_datapoints_by_assetid.py # Asset-specific extractor
│   ├── N8N_Flow2_Corrected.json         # N8N workflow (corrected)
│   └── Compass_Agent_All_Tools (2).json # Reference flow (colleague)
│
├── 📖 DOCUMENTATION
│   ├── README.md                         # This file
│   ├── SOLUTION_SUMMARY.md               # Complete solution overview
│   ├── claude.md                         # User guide for extract_datapoints.py
│   ├── QUICK_START.md                    # Quick reference
│   ├── IMPLEMENTATION_SUMMARY.md         # Technical details
│   │
│   ├── N8N_FLOW2_SETUP_GUIDE.md          # N8N setup instructions
│   ├── N8N_FLOW2_DIAGRAM.md              # Visual flow diagram
│   └── N8N_NODE_SNIPPETS.md              # Code snippets for nodes
│
├── 🧪 TEST SCRIPTS
│   ├── test_alarm_minimal.py             # Minimal alarm test
│   ├── quick_alarm_test.py               # Quick alarm test
│   └── test_extract_demo.py              # Demo workflow
│
├── 📓 NOTEBOOKS
│   └── alerts and labeled events_WORKING_Rev.03.ipynb
│
└── 📸 SCREENSHOTS
    ├── Flow 1.jpg                        # Original flow 1
    └── Flow 2.jpg                        # Original flow 2
```

---

## 🔧 Tools Description

### 1. **extract_datapoints.py** (Main Tool)
**Purpose:** Extract alarms and/or datapoints with hierarchical filtering

**Features:**
- 3 extraction modes: Datapoints only, Alarms only, or Both
- Alarm status filtering: Active, Inactive, or All
- Time selection: Last N hours or specific date range
- Hierarchical asset filtering: Site → Building → Data Hall → Power Center
- Property selection: Choose specific sensors to extract
- CSV export: Timestamped output files

**Usage:**
```bash
python extract_datapoints.py
# Follow interactive prompts
```

**Read:** `claude.md` for detailed guide

---

### 2. **extract_datapoints_by_assetid.py** (Asset-Specific)
**Purpose:** Extract datapoints for a specific AssetId (e.g., from an alarm)

**Features:**
- Direct AssetId targeting (no asset discovery needed)
- Property filtering by keywords (e.g., "temperature", "humidity")
- Time window calculation (e.g., ±1 hour from alarm)
- Automatic property discovery for the asset
- CSV export with structured datapoints

**Usage:**
```python
from extract_datapoints_by_assetid import extract_datapoints_for_asset
from datetime import datetime, timedelta

asset_id = 6504  # From alarm's pathIds
alarm_time = datetime(2025, 1, 14, 12, 0, 0)

df = extract_datapoints_for_asset(
    asset_id=asset_id,
    start_time=alarm_time - timedelta(hours=1),
    end_time=alarm_time + timedelta(hours=1),
    property_filter=['Temp', 'Temperature'],
    max_points=500
)

df.to_csv('output.csv', index=False)
```

**Test Results:** ✅ Extracted 17,990 datapoints for AssetId 6504

---

### 3. **N8N_Flow2_Corrected.json** (Automated Workflow)
**Purpose:** Automated HVAC alarm analysis with datapoint extraction

**Workflow:**
```
Trigger (12h) → Get Token → Fetch Alarms → Parse → Filter HVAC
→ Extract AssetId → Fetch Properties → Calculate Time Window
→ Fetch Datapoints → Analyze Trends → Format Report → Save (JSON + CSV)
```

**Key Features:**
- Automatic every 12 hours
- Extracts AssetId from alarm's pathIds
- Fetches properties for that specific asset
- Gets datapoints ±1 hour from alarm time
- Calculates statistics (min/max/avg)
- Outputs JSON report + CSV datapoints

**Setup:**
1. Import `N8N_Flow2_Corrected.json` in N8N
2. Read `N8N_FLOW2_SETUP_GUIDE.md`
3. Test with manual trigger
4. Activate automatic trigger

---

## 📊 Key Concepts

### AssetId Extraction
```
Alarm pathIds: "1 > 2 > 3 > 6504 > 92870"
AssetId = parts[-2] = 6504
```

### Time Window Calculation
```
Alarm time: 2025-01-14T11:58:03.243Z
Start time: 2025-01-14T10:58:03.243Z (-1 hour)
End time:   2025-01-14T12:58:03.243Z (+1 hour)
```

### Property Filtering
```
Keywords: ['temp', 'temperature', 'humidity', 'alarm', 'rh']
37 properties → 10 relevant properties
```

---

## 🎯 Use Cases

### Use Case 1: Daily Alarm Report
```bash
# Extract last 24 hours of active HVAC alarms
python extract_datapoints.py
Mode: 2 (Alarms only)
Time: Last 24 hours
Status: Active only
```

### Use Case 2: Alarm Investigation
```python
# Investigate specific alarm with datapoints
asset_id = 6504  # From alarm
alarm_time = datetime(2025, 1, 14, 12, 0, 0)

df = extract_datapoints_for_asset(
    asset_id=asset_id,
    start_time=alarm_time - timedelta(hours=2),
    end_time=alarm_time + timedelta(hours=2),
    property_filter=None  # All properties
)
```

### Use Case 3: Automated Monitoring
```
# Use N8N Flow 2
- Runs every 12 hours
- Extracts HVAC alarms
- Gets datapoints for each alarm
- Sends email/Slack notification
- Saves to database
```

---

## 📖 Documentation Guide

| File | When to Read |
|------|--------------|
| `README.md` | Start here (overview) |
| `SOLUTION_SUMMARY.md` | Complete technical solution |
| `QUICK_START.md` | Quick reference for scripts |
| `claude.md` | Detailed guide for extract_datapoints.py |
| `N8N_FLOW2_SETUP_GUIDE.md` | Setting up N8N flow |
| `N8N_FLOW2_DIAGRAM.md` | Understanding flow architecture |
| `N8N_NODE_SNIPPETS.md` | Copy-paste code for nodes |
| `IMPLEMENTATION_SUMMARY.md` | Technical implementation details |

---

## 🧪 Testing

### Test Alarm Extraction
```bash
python test_alarm_minimal.py
```

### Test Datapoint Extraction
```bash
python extract_datapoints_by_assetid.py
```

### Test N8N Flow
1. Import in N8N
2. Add Manual Trigger node
3. Execute workflow
4. Check output files

---

## 🔍 API Endpoints Used

| Endpoint | Purpose | Used In |
|----------|---------|---------|
| `/Token` | Authentication | All tools |
| `/api/Search/AlertIndex` | Fetch alarms | extract_datapoints.py, N8N Flow |
| `/api/Organization/ListAssets` | List all assets | extract_datapoints.py |
| `/api/Asset/PropertyData` | Get asset properties | extract_datapoints_by_assetid.py, N8N Flow |
| `/api/Asset/TrendData` | Get time series data | All tools |

---

## 📊 Output Files

### Alarms CSV
```csv
alertId,type,message,startTime,priority,status
123456,HVAC Return Air Temperature High,DFW-1-1A1-Cont-HVAC-AC-5...,2025-01-14T11:58:03.243Z,1,Active
```

### Datapoints CSV
```csv
PropertyId,PropertyName,Timestamp,Value,Units
92912,Zone 1 Room Temperature,2025-01-14T11:00:00Z,75.5,F
```

### JSON Report (N8N)
```json
{
  "Report Type": "HVAC Alarm Analysis",
  "Alert ID": 123456,
  "Machine Name": "DFW-1-1A1-Cont-HVAC-AC-5",
  "Statistics": {
    "92912": {"min": 68.5, "max": 85.2, "avg": 75.8}
  }
}
```

---

## 🛠️ Prerequisites

### Software
- Python 3.7+
- N8N (optional, for automated workflows)

### Python Packages
```bash
pip install asyncio aiohttp pandas requests
```

### Network
- Proxy: http://127.0.0.1:9000/
- Access to: ttappusw.insight.connect.aveva.com

### Credentials
- Username: giovanni.piva@se.com
- Password: (configured in scripts)

---

## 🐛 Troubleshooting

### Problem: "No alarms found"
→ Increase time range or remove status filter

### Problem: "No properties found"
→ Verify AssetId is correct

### Problem: "401 Unauthorized"
→ Check credentials in script

### Problem: "500 Server Error"
→ Check date range is valid (not future dates)

**See:** Each tool's documentation for specific troubleshooting

---

## 🔄 Comparison: Python vs N8N

| Feature | Python Scripts | N8N Flow |
|---------|----------------|----------|
| **Setup** | Quick (run script) | Requires N8N install |
| **Automation** | Manual or cron job | Built-in scheduler |
| **Customization** | Full code control | Visual node editing |
| **Learning Curve** | Python knowledge | N8N workflow knowledge |
| **Best For** | Ad-hoc analysis | Continuous monitoring |

---

## 🎯 Recommendations

**For one-time analysis:**
→ Use `extract_datapoints.py` or `extract_datapoints_by_assetid.py`

**For automated monitoring:**
→ Use `N8N_Flow2_Corrected.json`

**For investigation:**
→ Use `extract_datapoints_by_assetid.py` with specific AssetId from alarm

---

## 📝 Version History

- **v2.0** (2025-01-15): Added alarm extraction + N8N flow corrected
- **v1.0** (2025-01-14): Initial datapoint extractor

---

## 🆘 Support

**For questions:**
1. Read relevant documentation file
2. Check troubleshooting section
3. Review test scripts for examples
4. Contact system administrator

---

## 🙏 Credits

- **Original Flow:** Colleague's Compass Agent
- **Working Notebook:** alerts and labeled events_WORKING_Rev.03.ipynb
- **Enhanced By:** Claude (Anthropic)
- **Maintained By:** Giovanni Piva

---

**Ready to extract alarms and datapoints!** 🚀
