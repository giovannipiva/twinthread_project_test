"""
Upload HVAC Documentation to Qdrant Vector Database
This script extracts text from PDFs, generates embeddings, and uploads to Qdrant for RAG.
"""

import os
import sys
from pathlib import Path
from typing import List, Dict
import json

try:
    from qdrant_client import QdrantClient
    from qdrant_client.models import Distance, VectorParams, PointStruct
except ImportError:
    print("ERROR: qdrant-client not installed.")
    print("Install with: pip install qdrant-client")
    sys.exit(1)

try:
    import PyPDF2
except ImportError:
    print("ERROR: PyPDF2 not installed.")
    print("Install with: pip install PyPDF2")
    sys.exit(1)

# Optional: OpenAI for embeddings (can use alternatives)
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("WARNING: openai not installed. Will use sentence-transformers instead.")
    print("For best quality, install: pip install openai")

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    if not OPENAI_AVAILABLE:
        print("ERROR: No embedding model available!")
        print("Install either: pip install openai")
        print("Or: pip install sentence-transformers")
        sys.exit(1)

# --- CONFIGURATION ---
QDRANT_HOST = "localhost"
QDRANT_PORT = 6333
COLLECTION_NAME = "hvac_docs"

# Embedding model selection
USE_OPENAI = OPENAI_AVAILABLE  # Set to False to force sentence-transformers
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
EMBEDDING_MODEL = "text-embedding-3-small"  # OpenAI
VECTOR_SIZE = 1536  # OpenAI: 1536, sentence-transformers: 384

# Chunking parameters
CHUNK_SIZE = 1000  # characters per chunk
CHUNK_OVERLAP = 200  # overlap between chunks

# PDF directory (adjust to your path)
PDF_DIRECTORY = "."  # Current directory, or specify path like "C:/hvac_manuals/"


# --- TEXT EXTRACTION ---

def extract_text_from_pdf(pdf_path: str) -> List[Dict]:
    """
    Extract text from PDF file, page by page.
    Returns list of dicts: [{"page": 1, "text": "..."}]
    """
    chunks = []
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page_num, page in enumerate(pdf_reader.pages):
                text = page.extract_text()
                if text.strip():
                    chunks.append({
                        "page": page_num + 1,
                        "text": text.strip()
                    })
        print(f"  ✓ Extracted {len(chunks)} pages from {Path(pdf_path).name}")
        return chunks
    except Exception as e:
        print(f"  ✗ Failed to extract from {pdf_path}: {e}")
        return []


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """
    Split text into overlapping chunks.
    """
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks


# --- EMBEDDING GENERATION ---

def generate_embeddings_openai(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings using OpenAI API.
    """
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY not set! Set environment variable or edit script.")

    openai.api_key = OPENAI_API_KEY
    embeddings = []

    for i, text in enumerate(texts):
        try:
            response = openai.Embedding.create(
                model=EMBEDDING_MODEL,
                input=text[:8000]  # OpenAI limit
            )
            embeddings.append(response['data'][0]['embedding'])
            if (i + 1) % 10 == 0:
                print(f"    Generated {i+1}/{len(texts)} embeddings...")
        except Exception as e:
            print(f"    ✗ Embedding failed for chunk {i}: {e}")
            embeddings.append([0.0] * VECTOR_SIZE)  # Fallback zero vector

    return embeddings


def generate_embeddings_local(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings using sentence-transformers (local, free).
    """
    model = SentenceTransformer('all-MiniLM-L6-v2')
    embeddings = model.encode(texts, show_progress_bar=True)
    return embeddings.tolist()


# --- QDRANT OPERATIONS ---

def init_qdrant_collection(client: QdrantClient, vector_size: int):
    """
    Create or recreate Qdrant collection.
    """
    try:
        client.delete_collection(collection_name=COLLECTION_NAME)
        print(f"  ✓ Deleted existing collection '{COLLECTION_NAME}'")
    except:
        pass

    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
    )
    print(f"  ✓ Created collection '{COLLECTION_NAME}' (vector size: {vector_size})")


def upload_to_qdrant(client: QdrantClient, points: List[PointStruct]):
    """
    Upload points to Qdrant in batches.
    """
    batch_size = 100
    for i in range(0, len(points), batch_size):
        batch = points[i:i+batch_size]
        client.upsert(
            collection_name=COLLECTION_NAME,
            points=batch
        )
        print(f"  ✓ Uploaded batch {i//batch_size + 1} ({len(batch)} points)")


# --- MAIN WORKFLOW ---

def main():
    print("\n" + "="*60)
    print("HVAC Documentation Upload to Qdrant")
    print("="*60 + "\n")

    # 1. Connect to Qdrant
    print("Step 1: Connecting to Qdrant...")
    try:
        client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
        print(f"  ✓ Connected to Qdrant at {QDRANT_HOST}:{QDRANT_PORT}")
    except Exception as e:
        print(f"  ✗ Failed to connect to Qdrant: {e}")
        print("\n  Make sure Qdrant is running:")
        print("  docker run -p 6333:6333 qdrant/qdrant")
        sys.exit(1)

    # 2. Select embedding model
    print("\nStep 2: Selecting embedding model...")
    if USE_OPENAI and OPENAI_AVAILABLE and OPENAI_API_KEY:
        print(f"  ✓ Using OpenAI embeddings ({EMBEDDING_MODEL})")
        embedding_func = generate_embeddings_openai
        vector_size = 1536
    elif SENTENCE_TRANSFORMERS_AVAILABLE:
        print("  ✓ Using Sentence Transformers (local, free)")
        embedding_func = generate_embeddings_local
        vector_size = 384
    else:
        print("  ✗ No embedding model available!")
        sys.exit(1)

    # 3. Initialize collection
    print("\nStep 3: Initializing Qdrant collection...")
    init_qdrant_collection(client, vector_size)

    # 4. Find PDF files
    print(f"\nStep 4: Scanning for PDFs in '{PDF_DIRECTORY}'...")
    pdf_files = list(Path(PDF_DIRECTORY).glob("*.pdf"))
    if not pdf_files:
        print("  ✗ No PDF files found!")
        print(f"  Place PDFs in: {Path(PDF_DIRECTORY).absolute()}")
        sys.exit(1)
    print(f"  ✓ Found {len(pdf_files)} PDF files")

    # 5. Process each PDF
    print("\nStep 5: Processing PDFs...")
    all_points = []
    point_id = 0

    for pdf_path in pdf_files:
        print(f"\n  Processing: {pdf_path.name}")

        # Extract text
        pages = extract_text_from_pdf(str(pdf_path))
        if not pages:
            continue

        # Chunk text
        chunks_with_metadata = []
        for page_data in pages:
            page_chunks = chunk_text(page_data["text"])
            for chunk_idx, chunk in enumerate(page_chunks):
                chunks_with_metadata.append({
                    "text": chunk,
                    "source": pdf_path.name,
                    "page": page_data["page"],
                    "chunk": chunk_idx
                })

        print(f"  ✓ Created {len(chunks_with_metadata)} chunks")

        # Generate embeddings
        print("  ⏳ Generating embeddings...")
        texts = [c["text"] for c in chunks_with_metadata]
        embeddings = embedding_func(texts)

        # Create Qdrant points
        for chunk_data, embedding in zip(chunks_with_metadata, embeddings):
            point = PointStruct(
                id=point_id,
                vector=embedding,
                payload={
                    "text": chunk_data["text"],
                    "source": chunk_data["source"],
                    "page": chunk_data["page"],
                    "chunk": chunk_data["chunk"]
                }
            )
            all_points.append(point)
            point_id += 1

        print(f"  ✓ Prepared {len(chunks_with_metadata)} points for upload")

    # 6. Upload to Qdrant
    print(f"\nStep 6: Uploading {len(all_points)} points to Qdrant...")
    upload_to_qdrant(client, all_points)

    # 7. Verify
    print("\nStep 7: Verifying upload...")
    collection_info = client.get_collection(collection_name=COLLECTION_NAME)
    print(f"  ✓ Collection '{COLLECTION_NAME}' now contains {collection_info.points_count} points")

    # 8. Test search
    print("\nStep 8: Testing search...")
    test_query = "HVAC high pressure alarm"
    print(f"  Test query: '{test_query}'")

    test_embedding = embedding_func([test_query])[0]
    search_result = client.search(
        collection_name=COLLECTION_NAME,
        query_vector=test_embedding,
        limit=3
    )

    print(f"\n  Top results:")
    for i, result in enumerate(search_result):
        print(f"\n  [{i+1}] Score: {result.score:.3f}")
        print(f"      Source: {result.payload['source']}, Page: {result.payload['page']}")
        print(f"      Text: {result.payload['text'][:100]}...")

    print("\n" + "="*60)
    print("✓ Upload complete! Qdrant is ready for use in n8n.")
    print("="*60 + "\n")

    # Print n8n integration instructions
    print("To use in n8n workflow:")
    print(f"1. Query URL: http://{QDRANT_HOST}:{QDRANT_PORT}/collections/{COLLECTION_NAME}/points/search")
    print("2. Method: POST")
    print("3. Body: {\"vector\": [...], \"limit\": 5, \"with_payload\": true}")
    print("\nSee 'qdrant_setup_guide.md' for full n8n integration instructions.\n")


if __name__ == "__main__":
    main()
