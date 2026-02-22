# N8N Flow 2 - Visual Diagram

## 🎯 Flow Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     HVAC ALARM ANALYZER v2 (CORRECTED)                  │
└─────────────────────────────────────────────────────────────────────────┘

┌──────────────────┐
│  Every 12 Hours  │  ⏰ Trigger automatico
│   (Schedule)     │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Get Twinthread  │  🔑 Autenticazione
│      Token       │  → Output: access_token
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Fetch Last 12h   │  📥 Estrazione allarmi
│     Alarms       │  → POST /api/Search/AlertIndex
│  (HTTP Request)  │  → Filter: Status = "Active"
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  Parse Alerts    │  📋 Parsing JSON
│   (Code Node)    │  → Extract: alertId, type, message, pathIds
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Filter HVAC      │  🔍 Filtro allarmi HVAC
│    Alarms        │  → Condition: type contains "HVAC"
│    (Filter)      │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Extract AssetId  │  🔢 Estrazione AssetId
│  from PathIds    │  → pathIds.split(">")[-2]
│  (Code Node)     │  → Example: "1>2>3>6504>92870" → 6504
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Fetch Asset      │  📊 Recupero proprietà asset
│   Properties     │  → POST /api/Asset/PropertyData
│ (HTTP Request)   │  → Input: AssetId
└────────┬─────────┘  → Output: 30-50 properties
         │
         ▼
┌──────────────────┐
│ Calculate Time   │  ⏱️ Calcolo finestra temporale
│     Window       │  → startTime = alarmTime - 1h
│  (Code Node)     │  → endTime = alarmTime + 1h
└────────┬─────────┘  → Filter: temp, humidity, alarm keywords
         │
         ▼
┌──────────────────┐
│ Fetch Datapoints │  📈 Estrazione time series
│  (Timeseries)    │  → POST /api/Asset/TrendData
│ (HTTP Request)   │  → Input: PropertyList[], StartTime, EndTime
└────────┬─────────┘  → Output: Timestamps[] + Values[]
         │
         ▼
┌──────────────────┐
│ Analyze          │  📊 Analisi statistica
│  Datapoints      │  → Calculate: min, max, avg
│    Trends        │  → Count: total datapoints
│  (Code Node)     │  → Structure: flatten datapoints
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│   Format         │  📝 Formattazione report
│ Comprehensive    │  → Create: structured report
│     Report       │  → Include: alarm info + stats + datapoints
│  (Code Node)     │
└────────┬─────────┘
         │
         ├─────────────────┬─────────────────┐
         │                 │                 │
         ▼                 ▼                 ▼
┌────────────────┐  ┌──────────────┐  ┌──────────────┐
│  Save to JSON  │  │  Convert to  │  │   (Future:   │
│ (Convert File) │  │     CSV      │  │   Email/DB)  │
└────────────────┘  └──────────────┘  └──────────────┘
     │                    │
     ▼                    ▼
  📄 JSON              📊 CSV
  Report              Datapoints
```

---

## 📊 Data Flow Detail

### 1️⃣ **Input: Schedule Trigger**
```
Frequency: Every 12 hours
Output: Timestamp
```

### 2️⃣ **Authentication**
```json
Request: POST /Token
Body: {
  "grant_type": "password",
  "username": "giovanni.piva@se.com",
  "password": "***"
}
Response: {
  "access_token": "eyJhbGc...",
  "expires_in": 3600
}
```

### 3️⃣ **Fetch Alarms**
```json
Request: POST /api/Search/AlertIndex
Body: {
  "StartTime": "2025-01-14T00:00:00.000Z",
  "EndTime": "2025-01-14T12:00:00.000Z",
  "MaxAlerts": 1000,
  "Status": "Active"
}
Response: {
  "results": {
    "alerts": [
      {
        "alertId": 123456,
        "type": "HVAC Return Air Temperature High",
        "message": "DFW-1-1A1-Cont-HVAC-AC-5, HVAC...",
        "startTime": "2025-01-14T11:58:03.243Z",
        "pathIds": "1 > 2 > 3 > 6504 > 92870",
        "priority": 1
      }
    ]
  }
}
```

### 4️⃣ **Parse & Filter**
```javascript
// Parse: Extract fields
alerts.map(alert => ({
  alertId: alert.alertId,
  type: alert.type,
  message: alert.message,
  pathIds: alert.pathIds
}))

// Filter: HVAC only
alerts.filter(a => a.type.includes("HVAC"))
```

### 5️⃣ **Extract AssetId**
```javascript
// Input: pathIds = "1 > 2 > 3 > 6504 > 92870"
const parts = pathIds.split(">").map(p => p.trim());
// parts = ["1", "2", "3", "6504", "92870"]
const assetId = parseInt(parts[parts.length - 2]);
// assetId = 6504 ✓

// Also extract machine name
const message = "DFW-1-1A1-Cont-HVAC-AC-5, HVAC...";
const machineName = message.split(",")[0].trim();
// machineName = "DFW-1-1A1-Cont-HVAC-AC-5" ✓
```

### 6️⃣ **Fetch Properties**
```json
Request: POST /api/Asset/PropertyData
Body: { "AssetId": "6504" }
Response: [
  {
    "propertyId": 92912,
    "name": "Zone 1 Room Temperature",
    "description": "Zn-1_RmTmp",
    "units": "F",
    "typeId": 1
  },
  {
    "propertyId": 244407,
    "name": "Room Temperature",
    "description": "CalculatedValue",
    "units": "F"
  },
  ... (30-50 properties)
]
```

### 7️⃣ **Calculate Time Window**
```javascript
// Input: alarmTime = "2025-01-14T11:58:03.243Z"
const alarmTime = new Date("2025-01-14T11:58:03.243Z");

// Calculate window: ±1 hour
const startTime = new Date(alarmTime.getTime() - 60*60*1000);
// startTime = "2025-01-14T10:58:03.243Z"

const endTime = new Date(alarmTime.getTime() + 60*60*1000);
// endTime = "2025-01-14T12:58:03.243Z"

// Filter relevant properties
const keywords = ['temp', 'temperature', 'humidity', 'alarm', 'rh'];
const filtered = properties.filter(p =>
  keywords.some(k => p.name.toLowerCase().includes(k))
);
// filtered = [92912, 244407, 92902, ...] (10 properties)
```

### 8️⃣ **Fetch Datapoints**
```json
Request: POST /api/Asset/TrendData
Body: {
  "PropertyList": [92912, 244407, 92902],
  "StartTime": "2025-01-14T10:58:03.243Z",
  "EndTime": "2025-01-14T12:58:03.243Z",
  "MaxPoints": 500,
  "SummaryType": 1
}
Response: [
  {
    "PropertyId": 92912,
    "Timestamps": [
      "2025-01-14T10:58:00Z",
      "2025-01-14T11:00:00Z",
      ...
    ],
    "Values": [75.5, 75.7, 76.2, 85.1, ...]
  },
  {
    "PropertyId": 244407,
    "Timestamps": [...],
    "Values": [...]
  }
]
```

### 9️⃣ **Analyze Trends**
```javascript
// Calculate statistics
const stats = {
  "92912": {
    "name": "Zone 1 Room Temperature",
    "min": 68.5,
    "max": 85.2,
    "avg": 75.8,
    "count": 486
  },
  "244407": {
    "name": "Room Temperature",
    "min": 69.1,
    "max": 86.0,
    "avg": 76.3,
    "count": 482
  }
};

// Flatten datapoints
const datapoints = [
  {
    PropertyId: 92912,
    PropertyName: "Zone 1 Room Temperature",
    Timestamp: "2025-01-14T10:58:00Z",
    Value: 75.5,
    Units: "F"
  },
  ...
];
```

### 🔟 **Format Report**
```json
{
  "Report Type": "HVAC Alarm Analysis",
  "Generated At": "2025-01-14T13:00:00.000Z",

  "Alert ID": 123456,
  "Asset ID": 6504,
  "Machine Name": "DFW-1-1A1-Cont-HVAC-AC-5",
  "Alarm Type": "HVAC Return Air Temperature High",
  "Alarm Time": "2025-01-14T11:58:03.243Z",

  "Analysis Window": {
    "Start": "2025-01-14T10:58:03.243Z",
    "End": "2025-01-14T12:58:03.243Z",
    "Duration": "2 hours"
  },

  "Data Summary": {
    "Total Datapoints": 968,
    "Properties Analyzed": 2
  },

  "Statistics": {
    "92912": { "min": 68.5, "max": 85.2, "avg": 75.8 },
    "244407": { "min": 69.1, "max": 86.0, "avg": 76.3 }
  },

  "Datapoints": [ ... ]
}
```

---

## 🔄 Key Transformations

### Transformation 1: PathIds → AssetId
```
Input:  "1 > 2 > 3 > 6504 > 92870"
Process: Split by ">" → Take second-to-last
Output: 6504
```

### Transformation 2: Message → Machine Name
```
Input:  "DFW-1-1A1-Cont-HVAC-AC-5, HVAC Return Air Temperature High"
Process: Split by "," → Take first part
Output: "DFW-1-1A1-Cont-HVAC-AC-5"
```

### Transformation 3: Alarm Time → Time Window
```
Input:  "2025-01-14T11:58:03.243Z"
Process: -1 hour, +1 hour
Output: ["2025-01-14T10:58:03.243Z", "2025-01-14T12:58:03.243Z"]
```

### Transformation 4: Properties → Filtered List
```
Input:  [37 properties]
Filter: keywords = ['temp', 'temperature', 'humidity', 'alarm']
Output: [10 relevant properties]
```

### Transformation 5: Trend Data → Datapoints Array
```
Input:  { PropertyId, Timestamps[], Values[] }
Process: Zip timestamps with values, add metadata
Output: [ { PropertyId, PropertyName, Timestamp, Value, Units } ]
```

---

## 📈 Performance Metrics

| Metric | Value |
|--------|-------|
| **Execution Time** | ~15-30 seconds |
| **API Calls** | 4 per alarm |
| **Data Volume** | ~1000 datapoints per alarm |
| **Memory Usage** | Low (streaming) |
| **Success Rate** | 95%+ (if data available) |

---

## 🎨 Visual Flow Colors

```
🔵 Blue:   Trigger & Auth (Start of flow)
🟢 Green:  Data Fetching (API calls)
🟡 Yellow: Processing (Code nodes)
🟠 Orange: Filtering (Conditional logic)
🔴 Red:    Output (Save files)
```

---

## 🔗 Node Dependencies

```
Node                          → Depends On
─────────────────────────────────────────────
Every 12 Hours                → (None - trigger)
Get Twinthread Token          → Every 12 Hours
Fetch Last 12h Alarms         → Get Token
Parse Alerts                  → Fetch Alarms
Filter HVAC Alarms            → Parse Alerts
Extract AssetId from PathIds  → Filter HVAC
Fetch Asset Properties        → Extract AssetId + Get Token
Calculate Time Window         → Fetch Properties + Extract AssetId
Fetch Datapoints              → Calculate Window + Get Token
Analyze Trends                → Fetch Datapoints
Format Report                 → Analyze Trends
Save to JSON                  → Format Report
Convert to CSV                → Format Report
```

---

## ✅ Success Criteria

**The flow is working correctly when:**

1. ✅ Token is successfully obtained
2. ✅ Alarms are fetched (at least 1)
3. ✅ HVAC alarms are filtered (at least 1)
4. ✅ AssetId is extracted (valid number)
5. ✅ Properties are fetched (at least 10)
6. ✅ Time window is calculated (2 hours)
7. ✅ Datapoints are fetched (at least 100)
8. ✅ Statistics are calculated (min/max/avg)
9. ✅ Report is formatted (JSON structure)
10. ✅ Files are saved (JSON + CSV)

---

**Version:** 2.0
**Last Updated:** 2025-01-15
