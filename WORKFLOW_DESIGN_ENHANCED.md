# Enhanced HVAC Alarm Analyzer with RAG & Datapoint Analysis

## Overview
This document outlines the design for an improved n8n workflow that analyzes HVAC alarms with:
1. **Better RAG alternatives to Pinecone** (free/self-hosted)
2. **Machine identification** from alarm names
3. **Automatic datapoint retrieval** (3 hours before alert, 15-min granularity)
4. **AI-powered analysis** combining alert context + historical data trends

---

## 1. RAG ALTERNATIVES TO PINECONE

### Option A: **Qdrant** (Recommended)
**Pros:**
- ✅ Free self-hosted (Docker)
- ✅ Open-source, production-ready
- ✅ REST API compatible with n8n HTTP Request nodes
- ✅ Fast vector search with HNSW algorithm
- ✅ Persistent storage, no data loss
- ✅ Support for metadata filtering

**Cons:**
- ❌ Requires local/server hosting
- ❌ Initial setup needed

**Implementation:**
```bash
# Run Qdrant locally
docker run -p 6333:6333 qdrant/qdrant

# Or use Qdrant Cloud (generous free tier)
# https://cloud.qdrant.io
```

**n8n Integration:**
- HTTP Request node for vector search
- Endpoint: `http://localhost:6333/collections/{collection_name}/points/search`
- Query payload: `{"vector": [...], "limit": 5}`

---

### Option B: **Chroma** (Simplest)
**Pros:**
- ✅ Lightweight, embeddable
- ✅ Python-based, easy to integrate
- ✅ Built-in embedding generation
- ✅ Local storage (SQLite)

**Cons:**
- ❌ No native n8n node (requires HTTP wrapper)
- ❌ Less scalable than Qdrant

**Implementation:**
```python
# Simple FastAPI wrapper for Chroma
from chromadb import Client
from fastapi import FastAPI

app = FastAPI()
client = Client()
collection = client.get_or_create_collection("hvac_docs")

@app.post("/search")
def search(query: str):
    results = collection.query(query_texts=[query], n_results=5)
    return results
```

---

### Option C: **Weaviate** (Enterprise-grade)
**Pros:**
- ✅ Cloud + self-hosted options
- ✅ GraphQL API
- ✅ Built-in vectorization modules
- ✅ Advanced filtering

**Cons:**
- ❌ More complex setup
- ❌ Heavier resource usage

---

### **RECOMMENDATION: Use Qdrant**
Best balance of:
- Free/open-source
- Production-ready
- Easy REST API integration with n8n
- Good documentation
- Active community

---

## 2. IMPROVED GEMINI RAG QUERY NODE

### Current Issues:
- Hardcoded generic prompt
- No context from uploaded documents
- Not using n8n AI nodes (more powerful)

### Solution A: Use n8n AI Agent with Gemini Model

**Replace current HTTP Request node with:**
```
n8n AI Agent Node
├─ Gemini Chat Model (google-generative-ai)
├─ Memory (Buffer Window)
└─ Tools:
   └─ Vector Store Retrieval (Qdrant)
```

**Benefits:**
- ✅ Native n8n AI agent capabilities
- ✅ Built-in conversation memory
- ✅ Automatic RAG context injection
- ✅ Better prompt engineering

### Solution B: Enhanced HTTP Request with Better Prompt

**Improved Prompt Structure:**
```json
{
  "contents": [{
    "parts": [{
      "text": "You are an expert HVAC technician for datacenter cooling systems.\n\n**ALARM DETAILS:**\nMachine: {{ $json.fullMachineName }}\nType: {{ $json.type }}\nMessage: {{ $json.message }}\nPriority: {{ $json.priorityName }}\nDuration: {{ $json.duration }} minutes\nStart Time: {{ $json.startTime }}\nEnd Time: {{ $json.endTime }}\n\n**RELEVANT DOCUMENTATION:**\n{{ $('Qdrant RAG Search').item.json.context }}\n\n**TASK:**\n1. Identify the most probable root cause\n2. Explain the technical mechanism causing this alarm\n3. List immediate troubleshooting steps\n4. Assess criticality (Low/Medium/High/Critical)\n5. Estimate time to resolve\n\n**FORMAT:** Provide a structured JSON response."
    }]
  }]
}
```

---

## 3. MACHINE IDENTIFICATION NODE

### Purpose:
Extract impacted machine name from alarm message.

**Example:**
- Input: `"IAD-1-1E-Cont-HVAC-AC-3, HVAC High Pressure, SCE-149577"`
- Output: `"IAD-1-1E-Cont-HVAC-AC-3"`

### Implementation (Code Node):

```javascript
// Extract Machine Name from Alarm
const items = $input.all();
const results = [];

for (const item of items) {
  const message = item.json.message || item.json.name || '';

  // Split by comma, take first part
  const machineName = message.split(',')[0].trim();

  // Additional validation: check if it matches site naming pattern
  const sitePattern = /^[A-Z]{3}-\d+-\w+-Cont-HVAC-AC-\d+$/;
  const isValid = sitePattern.test(machineName);

  results.push({
    json: {
      ...item.json,
      impactedMachine: isValid ? machineName : 'UNKNOWN',
      isValidMachine: isValid,
      originalMessage: message
    }
  });
}

return results;
```

---

## 4. ASSET MAPPING API ANALYSIS

### Available API Endpoints:

**1. List Assets by Organization:**
```
POST https://ttappusw.insight.connect.aveva.com/api/Organization/ListAssets
Body: {"organizationID": 1}
```
**Returns:** All assets with `friendlyId`, `assetId`, `description`

**2. Asset Property Data:**
```
POST https://ttappusw.insight.connect.aveva.com/api/Asset/PropertyData
Body: {"assetId": 12345}
```
**Returns:** List of properties (sensors) for that asset

**3. Trend Data (Time-Series):**
```
POST https://ttappusw.insight.connect.aveva.com/api/Asset/TrendData
Body: {
  "StartTime": "2026-01-22T08:00:00Z",
  "EndTime": "2026-01-22T11:00:00Z",
  "PropertyList": [101, 102, 103],
  "MaxPoints": 12,
  "SummaryType": "Interpolative"
}
```
**Returns:** Array of time-series data

---

### Asset Naming Convention:
Format: `{Site}-{Building}-{DataHall}{PowerCenter}-Cont-{System}-{Machine}`

Example: `IAD-1-1E-Cont-HVAC-AC-3`
- Site: IAD
- Building: 1
- DataHall: 1
- PowerCenter: E
- System: HVAC
- Machine: AC-3

---

### Mapping Strategy:

**Option 1: Cache-Based (Fast)**
```
On workflow start:
1. Fetch all assets from Organizations 1-10
2. Build in-memory map: {"IAD-1-1E-Cont-HVAC-AC-3": assetId}
3. Lookup assetId by machine name
```

**Option 2: On-Demand Search (Slower but dynamic)**
```
For each alarm:
1. Extract machine name
2. Query API with search filter
3. Find matching asset
```

**RECOMMENDATION:** Use Option 1 (cache) for performance.

---

## 5. DATAPOINT RETRIEVAL WORKFLOW

### Node: "Fetch Machine Datapoints"

**Inputs:**
- `impactedMachine`: "IAD-1-1E-Cont-HVAC-AC-3"
- `alertStartTime`: "2026-01-22T11:30:00Z"
- `assetId`: 12345 (from cache)

**Logic:**
1. Calculate time window: `alertStartTime - 3 hours` to `alertStartTime`
2. Fetch asset properties (sensors)
3. Request trend data with:
   - MaxPoints: 12 (3 hours * 4 points/hour = 12 for 15-min intervals)
   - SummaryType: "Interpolative"

**Code Implementation:**

```javascript
// Calculate time window
const alertTime = new Date($json.startTime);
const startTime = new Date(alertTime.getTime() - 3 * 60 * 60 * 1000); // -3 hours
const endTime = alertTime;

// Format for API
const startTimeStr = startTime.toISOString();
const endTimeStr = endTime.toISOString();

// Get assetId from cache
const assetId = $('Asset Cache').item.json.assetMap[$json.impactedMachine];

return {
  json: {
    ...$json,
    assetId: assetId,
    datapointStartTime: startTimeStr,
    datapointEndTime: endTimeStr,
    maxPoints: 12,
    summaryType: "Interpolative"
  }
};
```

---

## 6. AI ANALYSIS WITH ALERT + DATAPOINTS

### Node: "AI Root Cause Analysis"

**Inputs:**
1. Alert metadata (from Parse Alert)
2. Machine datapoints (from Fetch Machine Datapoints)
3. RAG context (from Qdrant)

**AI Model:** Claude Sonnet 3.5 (best reasoning)

**Prompt Template:**

```
You are an expert HVAC diagnostics engineer specializing in datacenter cooling systems.

**ALARM INFORMATION:**
Machine: {{ $json.impactedMachine }}
Alert Type: {{ $json.type }}
Message: {{ $json.message }}
Priority: {{ $json.priorityName }}
Alert Start: {{ $json.startTime }}
Duration: {{ $json.duration }} minutes

**HISTORICAL DATA (3 hours before alert):**
{{ $json.datapointSummary }}

**Key Observations:**
- Temperature trend: {{ $json.tempTrend }}
- Pressure readings: {{ $json.pressureReadings }}
- Anomalies detected: {{ $json.anomalies }}

**RELEVANT TECHNICAL DOCUMENTATION:**
{{ $('Qdrant RAG').item.json.context }}

**ANALYSIS REQUIRED:**

1. **Root Cause Identification:**
   - What is the most likely technical cause?
   - Which component likely failed or degraded?
   - Correlate datapoint trends with alarm type

2. **Impact Assessment:**
   - Severity: [Low/Medium/High/Critical]
   - Affected systems/zones
   - Risk of escalation

3. **Recommended Actions:**
   - Immediate steps (next 1 hour)
   - Short-term fixes (next 24 hours)
   - Long-term preventive measures

4. **Diagnostic Confidence:**
   - Confidence level: [%]
   - Additional data needed (if any)

**OUTPUT FORMAT:** Structured JSON
```

---

## WORKFLOW STRUCTURE

### New Workflow: "HVAC Alarm Analyzer v2 (Enhanced RAG + Datapoints)"

**Flow Diagram:**

```
[Schedule Trigger]
    ↓
[Get Twinthread Token]
    ↓
[Fetch Assets] → [Build Asset Cache Map]
    ↓
[Fetch Alarms (Last 12h)]
    ↓
[Parse Alerts]
    ↓
[Filter HVAC Alarms]
    ↓
[Extract Impacted Machine] ← NEW
    ↓
[Lookup Asset ID from Cache] ← NEW
    ↓
[Fetch Machine Properties] ← NEW
    ↓
[Fetch 3h Datapoints (15min)] ← NEW
    ↓
[Analyze Datapoint Trends] ← NEW
    ↓
[Qdrant RAG Search] ← IMPROVED
    ↓
[AI Root Cause Analysis] ← ENHANCED
    ↓
[Format Report]
    ↓
[Save to Excel]
```

---

## SUMMARY OF IMPROVEMENTS

| Feature | Current | Enhanced |
|---------|---------|----------|
| **RAG** | Pinecone (limited) | Qdrant (free, unlimited) |
| **Gemini Node** | Basic HTTP | AI Agent with vector tools |
| **Machine ID** | Manual parsing | Automatic extraction |
| **Datapoints** | None | 3h history, 15min intervals |
| **AI Analysis** | Text-only | Alert + data trends + RAG |
| **Output** | Raw JSON | Structured diagnostic report |

---

## NEXT STEPS

1. **Set up Qdrant:**
   ```bash
   docker run -p 6333:6333 -v $(pwd)/qdrant_data:/qdrant/storage qdrant/qdrant
   ```

2. **Upload HVAC manuals to Qdrant** (one-time):
   - Extract text from PDFs
   - Generate embeddings (Gemini/OpenAI)
   - Store in Qdrant collection

3. **Create new workflow** (copy from current, add new nodes)

4. **Test with sample alarm**

5. **Compare output quality** (old vs new)

---

**Author:** Claude Code Analysis
**Date:** 2026-01-22
**Version:** 1.0
