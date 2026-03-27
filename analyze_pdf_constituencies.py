#!/usr/bin/env python3
"""Check all constituency names actually in the PDF."""
import sys
from pathlib import Path
import re
sys.path.insert(0, str(Path(__file__).parent))

from pipeline.data_prep import DataPreparation

print("=" * 80)
print("ANALYZING CONSTITUENCIES IN PDF")
print("=" * 80)

data_prep = DataPreparation()

# Extract documents
print("\nExtracting documents from PDF...")
documents = data_prep.extract_and_chunk_documents()

# Look for "Constituency" mentions
constituency_pattern = re.compile(r'Constituency\s+\d+\s*\.\s*([A-Za-z\s]+?)(?:\n|$)', re.IGNORECASE)

constituencies_in_pdf = set()

for doc in documents:
    content = doc.content if hasattr(doc, 'content') else str(doc)
    matches = constituency_pattern.findall(content)
    for match in matches:
        clean = match.strip().lower()
        if clean:
            constituencies_in_pdf.add(clean)

print(f"\nFound {len(constituencies_in_pdf)} unique constituencies in PDF")

# Check if Kumarapalayam is there
if 'kumarapalayam' in constituencies_in_pdf:
    print("✓ 'kumarapalayam' FOUND in PDF")
else:
    print("✗ 'kumarapalayam' NOT FOUND in PDF")
    
    # Check for similar names
    print("\nSearching for similar names...")
    for c in sorted(constituencies_in_pdf):
        if 'kumar' in c:
            print(f"  - {c}")
    
    # Check all names
    if not [c for c in constituencies_in_pdf if 'kumar' in c]:
        print("\n  No 'kumar*' variants found at all!")
        
# Print first 20 for reference
print(f"\nFirst 20 constituencies in PDF:")
for c in sorted(list(constituencies_in_pdf)[:20]):
    print(f"  - {c}")

print("\n" + "=" * 80)
