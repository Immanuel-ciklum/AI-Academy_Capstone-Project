#!/usr/bin/env python3
"""Direct check of PDF for Kumarapalayam."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import PyPDF2
import re

pdf_path = Path("Election.pdf")

if not pdf_path.exists():
    print("✗ PDF not found!")
    sys.exit(1)

print("=" * 80)
print("SEARCHING PDF FILE FOR KUMARAPALAYAM")
print("=" * 80)

with open(pdf_path, 'rb') as f:
    reader = PyPDF2.PdfReader(f)
    total_pages = len(reader.pages)
    found = False
    
    for page_num in range(total_pages):
        page = reader.pages[page_num]
        text = page.extract_text()
        
        if 'kumarapalayam' in text.lower():
            found = True
            print(f"\n✓ Found 'Kumarapalayam' in page {page_num + 1}")
            
            # Extract context
            lines = text.split('\n')
            for i, line in enumerate(lines):
                if 'kumarapalayam' in line.lower():
                    start = max(0, i-2)
                    end = min(len(lines), i+5)
                    print(f"\nContext:")
                    for j in range(start, end):
                        marker = ">>>" if j == i else "   "
                        print(f"{marker} {lines[j]}")

if not found:
    print("\n✗ 'Kumarapalayam' NOT FOUND in PDF")
    print("\nThe PDF does not contain data for Kumarapalayam!")
    print("This explains why the system returns wrong results -")
    print("there's no correct data to return in the first place.")

print("\n" + "=" * 80)
