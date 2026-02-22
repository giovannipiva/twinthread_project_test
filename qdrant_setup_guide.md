# Qdrant Setup Guide for HVAC RAG

## Why Qdrant Instead of Pinecone?

| Feature | Pinecone (Limited) | Qdrant (Recommended) |
|---------|-------------------|----------------------|
| **Cost** | Free tier limited | Completely free (self-hosted) |
| **Storage** | Cloud only | Local + Cloud options |
| **Limits** | 1 index, 1 pod | Unlimited collections |
| **Performance** | Good | Excellent (HNSW) |
| **Setup** | Easy | Easy (Docker) |
| **Privacy** | Cloud-based | Self-hosted (data stays local) |

## Installation Options

### Option 1: Docker (Recommended)

**Start Qdrant locally:**
```bash
docker run -p 6333:6333 -p 6334:6334 \
  -v $(pwd)/qdrant_storage:/qdrant/storage:z \
  qdrant/qdrant
```

**For Windows PowerShell:**
```powershell
docker run -p 6333:6333 -p 6334:6334 -v ${PWD}/qdrant_storage:/qdrant/storage qdrant/qdrant
```

**Verify it's running:**
```bash
curl http://localhost:6333/collections
```

### Option 2: Qdrant Cloud (Free Tier)

1. Go to https://cloud.qdrant.io
2. Sign up (free account)
3. Create a cluster (1GB free)
4. Get API key and URL
5. Use in n8n workflow

### Option 3: Python Package (Development)

```bash
pip install qdrant-client
```

```python
from qdrant_client import QdrantClient

client = QdrantClient(":memory:")  # In-memory for testing
```

---

## Creating a Collection

### Via REST API:
```bash
curl -X PUT 'http://localhost:6333/collections/hvac_docs' \
  -H 'Content-Type: application/json' \
  -d '{
    "vectors": {
      "size": 1536,
      "distance": "Cosine"
    }
  }'
```

### Via Python:
```python
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

client = QdrantClient("localhost", port=6333)

client.create_collection(
    collection_name="hvac_docs",
    vectors_config=VectorParams(size=1536, distance=Distance.COSINE),
)
```

**Note:** Vector size depends on embedding model:
- OpenAI `text-embedding-3-small`: 1536 dimensions
- Google Gemini Embedding: 768 dimensions
- Sentence Transformers: 384-768 dimensions

---

## Uploading HVAC Manuals to Qdrant

Use the provided Python script: `upload_hvac_docs_to_qdrant.py`

**Features:**
- Extracts text from PDFs
- Splits into chunks (1000 chars)
- Generates embeddings (OpenAI/Gemini)
- Uploads to Qdrant with metadata

**Usage:**
```bash
python upload_hvac_docs_to_qdrant.py
```

---

## Querying Qdrant from n8n

### Node: HTTP Request

**Method:** POST
**URL:** `http://localhost:6333/collections/hvac_docs/points/search`

**Headers:**
```json
{
  "Content-Type": "application/json"
}
```

**Body:**
```json
{
  "vector": [0.123, 0.456, ...],  // Embedding of search query
  "limit": 5,
  "with_payload": true,
  "score_threshold": 0.7
}
```

**Response:**
```json
{
  "result": [
    {
      "id": "doc_1_chunk_0",
      "score": 0.95,
      "payload": {
        "text": "HVAC high pressure alarm indicates...",
        "source": "bard_manual.pdf",
        "page": 42
      }
    }
  ]
}
```

---

## Embedding Generation Options

### Option 1: OpenAI Embeddings (Best Quality)

```python
import openai

openai.api_key = "sk-..."
response = openai.Embedding.create(
    model="text-embedding-3-small",
    input="HVAC high pressure alarm"
)
embedding = response['data'][0]['embedding']  # 1536 dimensions
```

**n8n Implementation:**
```
[HTTP Request Node]
URL: https://api.openai.com/v1/embeddings
Headers: Authorization: Bearer sk-...
Body: {"model": "text-embedding-3-small", "input": "{{ $json.message }}"}
```

### Option 2: Google Gemini Embeddings (Free)

```python
import google.generativeai as genai

genai.configure(api_key="AIza...")
result = genai.embed_content(
    model="models/text-embedding-004",
    content="HVAC high pressure alarm"
)
embedding = result['embedding']  # 768 dimensions
```

### Option 3: Sentence Transformers (Local, Free)

```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')
embedding = model.encode("HVAC high pressure alarm")  # 384 dimensions
```

**Fastest for local setup, no API needed!**

---

## Complete n8n Workflow Integration

### Step 1: Generate Query Embedding

**Node:** HTTP Request (OpenAI)
```json
{
  "url": "https://api.openai.com/v1/embeddings",
  "method": "POST",
  "headers": {
    "Authorization": "Bearer sk-...",
    "Content-Type": "application/json"
  },
  "body": {
    "model": "text-embedding-3-small",
    "input": "{{ $json.message }}"
  }
}
```

### Step 2: Search Qdrant

**Node:** HTTP Request (Qdrant)
```json
{
  "url": "http://localhost:6333/collections/hvac_docs/points/search",
  "method": "POST",
  "body": {
    "vector": "{{ $('Generate Embedding').item.json.data[0].embedding }}",
    "limit": 5,
    "with_payload": true
  }
}
```

### Step 3: Extract Context

**Node:** Code
```javascript
const results = $input.item.json.result;
const context = results
  .map(r => r.payload.text)
  .join('\n\n---\n\n');

return {
  json: {
    ...$json,
    ragContext: context,
    topScore: results[0]?.score || 0
  }
};
```

### Step 4: Send to AI

**Node:** Claude Analysis (use `{{ $json.ragContext }}` in prompt)

---

## Monitoring & Maintenance

### Check Collection Info:
```bash
curl http://localhost:6333/collections/hvac_docs
```

### View Points Count:
```bash
curl http://localhost:6333/collections/hvac_docs | jq '.result.points_count'
```

### Delete Collection (Reset):
```bash
curl -X DELETE http://localhost:6333/collections/hvac_docs
```

### Browse Qdrant Web UI:
Open: http://localhost:6333/dashboard

---

## Troubleshooting

### Issue: "Connection refused to localhost:6333"
**Solution:** Make sure Qdrant Docker container is running:
```bash
docker ps | grep qdrant
```

### Issue: "Dimension mismatch"
**Solution:** Ensure embedding model matches collection vector size:
- Collection created with size=1536
- Embeddings generated with 1536-dimension model

### Issue: "No results found"
**Solution:** Check if documents were uploaded:
```bash
curl http://localhost:6333/collections/hvac_docs | jq '.result.points_count'
```

### Issue: "n8n can't reach localhost:6333"
**Solution:** If n8n is in Docker, use `host.docker.internal:6333` instead of `localhost:6333`

---

## Alternative: Simplified Setup with Gemini Native RAG

If Qdrant setup is too complex, consider using **Gemini Grounding with Google Search**:

```json
{
  "model": "gemini-2.0-flash",
  "contents": [{
    "parts": [{"text": "Analyze HVAC alarm: {{ $json.message }}"}]
  }],
  "tools": [{
    "google_search_retrieval": {
      "dynamic_retrieval_config": {
        "mode": "MODE_DYNAMIC",
        "dynamic_threshold": 0.7
      }
    }
  }]
}
```

**Pros:** No setup needed, Google handles RAG
**Cons:** Uses web search, not your specific manuals

---

## Recommended Architecture

For production use:

```
┌─────────────────┐
│   HVAC Manuals  │
│   (PDF/DOCX)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Extract Text   │
│  & Chunk        │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Generate       │
│  Embeddings     │
│  (OpenAI/Gemini)│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Qdrant DB     │
│   (localhost    │
│   or Cloud)     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   n8n Workflow  │
│   (Query on     │
│   each alarm)   │
└─────────────────┘
```

**Next Step:** Run `python upload_hvac_docs_to_qdrant.py` to populate your RAG database!
