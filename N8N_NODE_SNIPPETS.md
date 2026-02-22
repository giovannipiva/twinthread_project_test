# N8N Node Snippets - Quick Reference

Questi sono gli snippet di codice **copy-paste** per i nodi chiave del Flow 2.

---

## 🔑 Node 1: Get Twinthread Token

**Type:** HTTP Request

```json
{
  "method": "POST",
  "url": "https://ttappusw.insight.connect.aveva.com/Token",
  "sendBody": true,
  "contentType": "form-urlencoded",
  "bodyParameters": {
    "parameters": [
      {
        "name": "grant_type",
        "value": "password"
      },
      {
        "name": "username",
        "value": "giovanni.piva@se.com"
      },
      {
        "name": "password",
        "value": "Lapolapo79!"
      }
    ]
  }
}
```

**Output:** `access_token`

**How to use in other nodes:**
```
{{ $('Get Twinthread Token').item.json.access_token }}
```

---

## 📥 Node 2: Fetch Alarms

**Type:** HTTP Request

**Headers:**
```json
{
  "Authorization": "Bearer {{ $('Get Twinthread Token').item.json.access_token }}"
}
```

**Body (JSON):**
```json
{
  "StartTime": "{{ $now.minus(12, 'hours').toISO() }}",
  "EndTime": "{{ $now.toISO() }}",
  "MaxAlerts": 1000,
  "count": 1000,
  "IsPaginated": true,
  "Status": "Active",
  "QueryId": "custom",
  "SearchId": 37,
  "IsAssetActive": true,
  "ShouldIgnoreIsActive": true,
  "AlertRulesId": null,
  "AlertTagIds": [],
  "AlertTypeIds": [],
  "AssetClassIds": [],
  "AssetIds": [],
  "AssetModelId": null,
  "AssetTagIds": [],
  "ColumnIds": [],
  "Duration": "",
  "IsClassAndSearch": false,
  "IsTagAndSearch": false,
  "MaxDuration": null,
  "MinDuration": null,
  "OrganizationId": null,
  "ParentAssetId": null,
  "Priority": null,
  "SearchText": "",
  "ShouldIncludeInstantAlerts": false,
  "Skip": 0,
  "SortParameters": [],
  "ThreadId": null,
  "UseFavoriteAssets": false,
  "UseV2Time": null,
  "VerificationStatus": "None",
  "VisibleFilters": ["searchText", "timeSelectEventStateId", "timeSelectEventTypeId", "timeSelectAssetId", "isActive", "duration", "startTime", "endTime"]
}
```

**Variations:**

**All alarms (not just active):**
```json
"Status": null
```

**Last 24 hours:**
```json
"StartTime": "{{ $now.minus(24, 'hours').toISO() }}"
```

**Last 7 days:**
```json
"StartTime": "{{ $now.minus(7, 'days').toISO() }}"
```

---

## 📋 Node 3: Parse Alerts

**Type:** Code (JavaScript)

```javascript
// Extract alerts from API response
const response = $input.item.json;
const alerts = response?.results?.alerts || [];

// Return each alert as separate item
return alerts.map(alert => ({
  json: {
    alertId: alert.alertId,
    type: alert.type,
    message: alert.message,
    startTime: alert.startTime,
    priority: alert.priority,
    priorityName: alert.priorityName,
    pathIds: alert.pathIds,
    status: alert.status || 'Active',
    endTime: alert.endTime || null,
    propertyId: alert.propertyId || null,
    assetId: alert.assetId || null
  }
}));
```

---

## 🔍 Node 4: Filter HVAC Alarms

**Type:** Filter

**Conditions:**
```json
{
  "conditions": {
    "string": [
      {
        "value1": "={{ $json.type }}",
        "operation": "contains",
        "value2": "HVAC"
      }
    ]
  }
}
```

**Filter by priority (add to conditions):**
```json
"number": [
  {
    "value1": "={{ $json.priority }}",
    "operation": "equal",
    "value2": 1
  }
]
```

**Multiple alarm types:**
```json
{
  "conditions": {
    "string": [
      {
        "value1": "={{ $json.type }}",
        "operation": "regex",
        "value2": "(HVAC|UPS|PDU)"
      }
    ]
  }
}
```

---

## 🔢 Node 5: Extract AssetId from PathIds

**Type:** Code (JavaScript)

```javascript
// Extract AssetId from pathIds
// pathIds format: "1 > 2 > 3 > 6504 > 92870"
// AssetId is the SECOND-TO-LAST element

const pathIds = $input.item.json.pathIds;

if (!pathIds || typeof pathIds !== 'string') {
  return [{ json: { error: 'No pathIds found', ...$input.item.json } }];
}

const parts = pathIds.split('>').map(p => p.trim());
const assetId = parseInt(parts[parts.length - 2]);

// Also extract machine name from message
// Format: "DFW-1-1A1-Cont-HVAC-AC-5, HVAC Return Air Temperature High"
const message = $input.item.json.message || '';
const machineName = message.split(',')[0].trim();

return [{
  json: {
    ...($input.item.json),
    assetId: assetId,
    machineName: machineName,
    pathIdsFull: pathIds
  }
}];
```

**Debugging version (with console logs):**
```javascript
const pathIds = $input.item.json.pathIds;
console.log('pathIds:', pathIds);

const parts = pathIds.split('>').map(p => p.trim());
console.log('parts:', parts);

const assetId = parseInt(parts[parts.length - 2]);
console.log('assetId:', assetId);

return [{
  json: {
    ...($input.item.json),
    assetId: assetId
  }
}];
```

---

## 📊 Node 6: Fetch Asset Properties

**Type:** HTTP Request

**Headers:**
```json
{
  "Authorization": "Bearer {{ $('Get Twinthread Token').item.json.access_token }}"
}
```

**Body (JSON):**
```json
{
  "AssetId": "{{ $json.assetId }}"
}
```

**URL:**
```
https://ttappusw.insight.connect.aveva.com/api/Asset/PropertyData
```

---

## ⏱️ Node 7: Calculate Time Window

**Type:** Code (JavaScript)

```javascript
// Calculate time window: alarm time ± 1 hour
const alarmTime = new Date($input.item.json.startTime);
const startTime = new Date(alarmTime.getTime() - 60 * 60 * 1000); // -1 hour
const endTime = new Date(alarmTime.getTime() + 60 * 60 * 1000);   // +1 hour

// Get all properties from the API response
const properties = $input.item.json || [];

// Filter for relevant properties (temperature, humidity, alarms)
const relevantKeywords = ['temp', 'temperature', 'humidity', 'alarm', 'rh', 'room'];

const filteredProperties = properties.filter(prop => {
  const name = (prop.name || '').toLowerCase();
  const desc = (prop.description || '').toLowerCase();
  return relevantKeywords.some(keyword => name.includes(keyword) || desc.includes(keyword));
});

const propertyIds = filteredProperties.map(p => p.propertyId);

return [{
  json: {
    alertId: $('Extract AssetId from PathIds').item.json.alertId,
    assetId: $('Extract AssetId from PathIds').item.json.assetId,
    machineName: $('Extract AssetId from PathIds').item.json.machineName,
    alarmType: $('Extract AssetId from PathIds').item.json.type,
    alarmTime: alarmTime.toISOString(),
    startTime: startTime.toISOString(),
    endTime: endTime.toISOString(),
    propertyIds: propertyIds,
    propertyCount: propertyIds.length,
    properties: filteredProperties.map(p => ({
      id: p.propertyId,
      name: p.name,
      description: p.description,
      units: p.units
    }))
  }
}];
```

**Variations:**

**±2 hours window:**
```javascript
const startTime = new Date(alarmTime.getTime() - 2 * 60 * 60 * 1000);
const endTime = new Date(alarmTime.getTime() + 2 * 60 * 60 * 1000);
```

**Different keywords (voltage, current, power):**
```javascript
const relevantKeywords = ['voltage', 'current', 'power', 'load', 'freq'];
```

**Get ALL properties (no filter):**
```javascript
const filteredProperties = properties; // Skip filtering
```

---

## 📈 Node 8: Fetch Datapoints (Timeseries)

**Type:** HTTP Request

**Headers:**
```json
{
  "Authorization": "Bearer {{ $('Get Twinthread Token').item.json.access_token }}"
}
```

**Body (JSON):**
```json
{
  "PropertyList": {{ JSON.stringify($json.propertyIds) }},
  "StartTime": "{{ $json.startTime }}",
  "EndTime": "{{ $json.endTime }}",
  "MaxPoints": 500,
  "SummaryType": 1
}
```

**URL:**
```
https://ttappusw.insight.connect.aveva.com/api/Asset/TrendData
```

**Variations:**

**More data points:**
```json
"MaxPoints": 1000
```

**Less data points (faster):**
```json
"MaxPoints": 100
```

**Different summary type:**
```json
"SummaryType": 0  // Raw data
```

---

## 📊 Node 9: Analyze Datapoints Trends

**Type:** Code (JavaScript)

```javascript
// Analyze trend data and prepare report
const alarmInfo = $('Calculate Time Window').item.json;
const trendData = $input.item.json;

// Convert trend data to structured format
const datapoints = [];

if (Array.isArray(trendData)) {
  trendData.forEach(propertyData => {
    const propertyId = propertyData.PropertyId;
    const timestamps = propertyData.Timestamps || [];
    const values = propertyData.Values || [];

    // Find property info
    const propInfo = alarmInfo.properties.find(p => p.id === propertyId) || {};

    timestamps.forEach((ts, idx) => {
      datapoints.push({
        PropertyId: propertyId,
        PropertyName: propInfo.name || `Property_${propertyId}`,
        Description: propInfo.description || '',
        Timestamp: ts,
        Value: values[idx],
        Units: propInfo.units || ''
      });
    });
  });
}

// Calculate statistics
const stats = {};
trendData.forEach(propertyData => {
  const propertyId = propertyData.PropertyId;
  const values = (propertyData.Values || []).filter(v => v !== null && !isNaN(v));

  if (values.length > 0) {
    const propInfo = alarmInfo.properties.find(p => p.id === propertyId) || {};

    stats[propertyId] = {
      name: propInfo.name,
      description: propInfo.description,
      min: Math.min(...values),
      max: Math.max(...values),
      avg: values.reduce((a, b) => a + b, 0) / values.length,
      count: values.length,
      units: propInfo.units
    };
  }
});

return [{
  json: {
    // Alarm info
    alertId: alarmInfo.alertId,
    assetId: alarmInfo.assetId,
    machineName: alarmInfo.machineName,
    alarmType: alarmInfo.alarmType,
    alarmTime: alarmInfo.alarmTime,

    // Time window
    analysisStartTime: alarmInfo.startTime,
    analysisEndTime: alarmInfo.endTime,

    // Data summary
    totalDatapoints: datapoints.length,
    propertiesAnalyzed: Object.keys(stats).length,

    // Statistics per property
    statistics: stats,

    // Raw datapoints
    datapoints: datapoints
  }
}];
```

**Add median calculation:**
```javascript
// Add this to the stats calculation
const sorted = [...values].sort((a, b) => a - b);
const median = values.length % 2 === 0
  ? (sorted[values.length / 2 - 1] + sorted[values.length / 2]) / 2
  : sorted[Math.floor(values.length / 2)];

stats[propertyId] = {
  ...stats[propertyId],
  median: median
};
```

---

## 📝 Node 10: Format Comprehensive Report

**Type:** Code (JavaScript)

```javascript
// Format comprehensive report
const data = $input.item.json;

// Create formatted report
const report = {
  "Report Type": "HVAC Alarm Analysis",
  "Generated At": new Date().toISOString(),

  "=== ALARM DETAILS ===": "",
  "Alert ID": data.alertId,
  "Asset ID": data.assetId,
  "Machine Name": data.machineName,
  "Alarm Type": data.alarmType,
  "Alarm Time": data.alarmTime,

  "=== ANALYSIS WINDOW ===": "",
  "Start Time": data.analysisStartTime,
  "End Time": data.analysisEndTime,
  "Window Duration": "2 hours (±1h from alarm)",

  "=== DATA SUMMARY ===": "",
  "Total Datapoints": data.totalDatapoints,
  "Properties Analyzed": data.propertiesAnalyzed,

  "=== STATISTICS ===": "",
  "Property Statistics": JSON.stringify(data.statistics, null, 2),

  "=== DATAPOINTS ===": "",
  "Datapoints Count": data.datapoints.length,
  "Datapoints": data.datapoints
};

return [{
  json: {
    report: report,
    // Keep original data for Excel export
    rawData: data
  }
}];
```

---

## 💾 Node 11: Save to JSON

**Type:** Convert to File

```json
{
  "operation": "toJson",
  "mode": "each",
  "options": {
    "fileName": "HVAC_Alarm_{{ $json.rawData.alertId }}_{{ $json.rawData.machineName }}_{{ $now.toFormat('yyyyMMdd_HHmmss') }}.json"
  }
}
```

---

## 📊 Node 12: Convert to CSV

**Type:** Convert to File

```json
{
  "operation": "toCSV",
  "jsonInput": "={{ JSON.stringify($json.rawData.datapoints) }}",
  "options": {
    "fileName": "datapoints_{{ $json.rawData.alertId }}_{{ $now.toFormat('yyyyMMdd_HHmmss') }}.csv"
  }
}
```

---

## 🔧 Utility Snippets

### Get current time in ISO format
```javascript
{{ $now.toISO() }}
```

### Get time X hours ago
```javascript
{{ $now.minus(24, 'hours').toISO() }}
```

### Format date
```javascript
{{ $now.toFormat('yyyy-MM-dd HH:mm:ss') }}
```

### Reference previous node
```javascript
{{ $('Node Name').item.json.fieldName }}
```

### Loop through array
```javascript
$input.all().map(item => item.json.field)
```

### Check if field exists
```javascript
{{ $json.field ?? 'default value' }}
```

### Convert timestamp format
```javascript
new Date($json.timestamp).toISOString()
```

---

## 📚 Common Patterns

### Pattern 1: Error Handling
```javascript
try {
  // Your code here
  return [{ json: { success: true, data: result } }];
} catch (error) {
  return [{ json: { success: false, error: error.message } }];
}
```

### Pattern 2: Conditional Output
```javascript
if ($json.value > 100) {
  return [{ json: { status: 'high', ...$json } }];
} else {
  return [{ json: { status: 'normal', ...$json } }];
}
```

### Pattern 3: Multiple Outputs
```javascript
return [
  { json: { type: 'A', data: dataA } },
  { json: { type: 'B', data: dataB } }
];
```

---

**Version:** 2.0
**Last Updated:** 2025-01-15
