#!/usr/bin/env python3
"""Diagnose why factual answer building is failing."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import re
import logging
logging.basicConfig(level=logging.DEBUG)

# Test the parsing logic manually
raw_data = """AVANAN K MALE 37 GENERAL IND Hat 43 0 43 0.02 29 SENTHILKUMAR C MALE 35 GENERAL IND COMPUTER 24 1 25 0.01 TURN OUT TOTAL: 181909 2760 184669 79.9"""

print("=" * 80)
print("TESTING CANDIDATE ROW PARSING")
print("=" * 80)

# Split into lines
lines = raw_data.split('\n')
print(f"\nInput has {len(lines)} lines")

# Look for patterns
print("\nSearching for candidate rows (lines with MALE/FEMALE)...")
for i, line in enumerate(lines):
    line = line.strip()
    if not line:
        continue
    
    # Check if it has MALE or FEMALE
    if 'MALE' in line or 'FEMALE' in line:
        print(f"\n[Line {i}] Found MALE/FEMALE:")
        print(f"  Full line: {line}")
        
        # Check if starts with digit
        if line and line[0].isdigit():
            print(f"  ✓ Starts with digit: {line[0]}")
            
            # Try pattern for candidate parsing
            pattern = re.compile(
                r"^\d+\s+(.+?)\s+(?:MALE|FEMALE)\s+\d+\s+(?:GENERAL|SC|ST)\s+([A-Z]+)\s+.*?\s(\d+)\s+(\d+)\s+(\d+)(?:\s+.*?([0-9]*\.[0-9]+))?(?:\s|$)",
                re.IGNORECASE,
            )
            match = pattern.match(line)
            if match:
                print(f"  ✓ MATCHES parsing pattern!")
                name = match.group(1)
                party = match.group(2)
                print(f"    Name: {name}")
                print(f"    Party: {party}")
            else:
                print(f"  ✗ Does NOT match parsing pattern")
                print(f"  Trying to understand structure...")
                
                # Manual split
                parts = line.split()
                print(f"  Parts ({len(parts)}): {parts[:10]}")

print("\n" + "=" * 80)
print("\nNow testing with actual pipeline...")
print("=" * 80)

try:
    from pipeline.agent import ElectionAgent
    from pipeline.rag_tools import RAGTools
    
    agent = ElectionAgent()
    rag = RAGTools()
    
    print("\n[STEP 1] Retrieve chunks for 'Who won in Kumarabalayam?'")
    query = "Who won in Kumarabalayam?"
    chunks = rag.search_election_db(query)
    print(f"Retrieved {len(chunks)} chunks")
    
    if chunks:
        print("\n[STEP 2] Check chunk contents")
        for i, chunk in enumerate(chunks[:2], 1):
            content = chunk.content if hasattr(chunk, 'content') else str(chunk)
            print(f"\nChunk {i}:")
            print(f"  Length: {len(content)} chars")
            print(f"  Preview: {content[:150]}...")
            
            # Check for kumarapalayam
            if 'kumarapalayam' in content.lower():
                print(f"  ✓ Contains 'kumarapalayam'")
            else:
                print(f"  ✗ Does NOT contain 'kumarapalayam'")
            
            # Check for MALE/FEMALE
            if 'MALE' in content or 'FEMALE' in content:
                print(f"  ✓ Contains 'MALE/FEMALE' (candidate data)")
            else:
                print(f"  ✗ No candidate data found")
    
    print("\n[STEP 3] Test factual answer building")
    if chunks:
        answer = agent._build_factual_answer_from_chunks(query, chunks)
        if answer:
            print(f"✓ Generated answer:")
            print(f"  {answer}")
        else:
            print(f"✗ _build_factual_answer_from_chunks returned EMPTY")
            print("\nDEBUGGING:")
            location = agent._extract_location(query)
            print(f"  Extracted location: '{location}'")
            
            corrected, conf = agent._get_best_constituency_match(location)
            print(f"  Best match: '{corrected}' ({conf:.0%} confidence)")
            
            # Check what's in merged context
            merged = "\n".join(
                c.content if hasattr(c, 'content') else str(c)
                for c in chunks
            )
            print(f"  Merged context length: {len(merged)} chars")
            print(f"  Contains '{corrected}'? {corrected.lower() in merged.lower()}")
            
            # Look for candidate lines manually
            lines = [l.strip() for l in merged.split('\n') if l.strip()]
            print(f"  Total lines in merged: {len(lines)}")
            
            candidate_line_count = 0
            for line in lines:
                if 'MALE' in line or 'FEMALE' in line:
                    candidate_line_count += 1
                    if candidate_line_count <= 3:
                        print(f"    Candidate line {candidate_line_count}: {line[:80]}...")
            
            print(f"  Total candidate lines: {candidate_line_count}")

except Exception as e:
    print(f"Error during pipeline test: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
