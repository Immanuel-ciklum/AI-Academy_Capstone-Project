#!/usr/bin/env python3
"""Test what's actually in the database for Kumarapalayam."""
import sys
import chromadb
from sentence_transformers import SentenceTransformer

# Initialize
print("Connecting to database...")
client = chromadb.PersistentClient(path="./chroma_db")
collection = client.get_collection(name="election_documents")

# Get all documents
all_data = collection.get(include=["documents", "metadatas"])
documents = all_data.get("documents", [])
metadatas = all_data.get("metadatas", []) if all_data else []

print(f"Total documents in database: {len(documents)}\n")

# Search semantically
embedding_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

query = "Who won in Kumarapalayam?"
print(f"Query: {query}")
print("=" * 80)

query_embedding = embedding_model.encode([query])
results = collection.query(
    query_embeddings=query_embedding.tolist(),
    n_results=10,
    include=["documents", "distances", "metadatas"]
)

if results and results["documents"]:
    for i, (doc, distance) in enumerate(zip(results["documents"][0], results["distances"][0]), 1):
        print(f"\n[RESULT {i}]")
        print(f"Distance: {distance:.4f}")
        
        # Check for expected names
        has_thangamani = 'THANGAMANI' in doc or 'thangamani' in doc.lower()
        has_venkat = 'VENKATACHALAM' in doc or 'venkatachalam' in doc.lower()
        has_kumarapalayam = 'kumarapalayam' in doc.lower()
        
        print(f"Has THANGAMANI: {has_thangamani}")
        print(f"Has VENKATACHALAM: {has_venkat}")
        print(f"Has kumarapalayam: {has_kumarapalayam}")
        
        # Show content preview
        lines = doc.split('\n')[:5]
        print(f"First 5 lines:")
        for line in lines:
            if line.strip():
                print(f"  {line[:100]}")
        
        # If it has the candidates, show more
        if has_thangamani or has_venkat:
            print(f"\n✓✓✓ FOUND TARGET CANDIDATES - Full content:")
            print(doc[:600])
            break

print("\n" + "=" * 80)
