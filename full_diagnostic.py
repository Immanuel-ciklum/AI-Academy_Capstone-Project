#!/usr/bin/env python3
"""Comprehensive diagnostic of what's being retrieved and why parsing fails."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

import re

try:
    from pipeline.rag_tools import RAGTools
    from pipeline.agent import ElectionAgent
    
    print("=" * 100)
    print("COMPREHENSIVE DIAGNOSTIC: KUMARAPALAYAM QUERY")
    print("=" * 100)
    
    rag = RAGTools()
    agent = ElectionAgent()
    
    query = "Who won in Kumarabalayam?"
    
    print(f"\n[STEP 1] RETRIEVE CHUNKS")
    print("-" * 100)
    chunks = rag.search_election_db(query)
    print(f"Retrieved {len(chunks)} chunks\n")
    
    for chunk_idx, chunk in enumerate(chunks[:5], 1):
        content = chunk.content if hasattr(chunk, 'content') else str(chunk)
        print(f"\n[CHUNK {chunk_idx}] ({len(content)} chars)")
        print(f"Score: {chunk.score if hasattr(chunk, 'score') else 'N/A'}")
        
        # Show full content
        print(f"CONTENT:")
        print(content[:500])
        if len(content) > 500:
            print(f"... ({len(content) - 500} more chars)")
        
        # Check for expected names
        has_thangamani = 'thangamani' in content.lower()
        has_venkatachalam = 'venkatachalam' in content.lower()
        has_kumarapalayam = 'kumarapalayam' in content.lower()
        
        print(f"\nContent checks:")
        print(f"  Contains 'THANGAMANI': {'✓' if has_thangamani else '✗'}")
        print(f"  Contains 'VENKATACHALAM': {'✓' if has_venkatachalam else '✗'}")
        print(f"  Contains 'kumarapalayam': {'✓' if has_kumarapalayam else '✗'}")
        
        # Look for rank 1 and 2 rows
        lines = content.split('\n')
        rank1_lines = [l for l in lines if re.match(r'^\s*1\s+', l)]
        rank2_lines = [l for l in lines if re.match(r'^\s*2\s+', l)]
        
        print(f"\nCandidate rows:")
        print(f"  Rank 1 rows found: {len(rank1_lines)}")
        if rank1_lines:
            for i, line in enumerate(rank1_lines[:2], 1):
                print(f"    {i}. {line[:100]}")
        
        print(f"  Rank 2 rows found: {len(rank2_lines)}")
        if rank2_lines:
            for i, line in enumerate(rank2_lines[:2], 1):
                print(f"    {i}. {line[:100]}")
    
    print(f"\n\n[STEP 2] TEST ANSWER BUILDING")
    print("-" * 100)
    
    answer = agent._build_factual_answer_from_chunks(query, chunks)
    
    if answer:
        print(f"✓ FACTUAL ANSWER GENERATED:")
        print(f"{answer}")
    else:
        print(f"✗ _build_factual_answer_from_chunks returned EMPTY")
        
        # Debug why
        print(f"\nDebugging answer-building logic:")
        
        location = agent._extract_location(query)
        print(f"  1. Extracted location: '{location}'")
        
        corrected, conf = agent._get_best_constituency_match(location)
        print(f"  2. Best match: '{corrected}' ({conf:.0%} confidence)")
        
        # Check merged context
        merged = "\n".join(
            c.content if hasattr(c, 'content') else str(c)
            for c in chunks
        )
        print(f"  3. Merged context length: {len(merged)} chars")
        
        # Check for location in context
        if corrected.lower() in merged.lower():
            print(f"  4. ✓ Location '{corrected}' found in merged context")
        else:
            print(f"  4. ✗ Location '{corrected}' NOT found in merged context")
        
        # Check for candidate rows
        raw_lines = [l.strip() for l in merged.split('\n') if l.strip()]
        rank1_count = sum(1 for l in raw_lines if re.match(r'^1\s+', l))
        rank2_count = sum(1 for l in raw_lines if re.match(r'^2\s+', l))
        
        print(f"  5. Rank 1 rows in merged: {rank1_count}")
        print(f"  6. Rank 2 rows in merged: {rank2_count}")
        
        # Try parsing first rank 1 found
        if rank1_count > 0:
            for line in raw_lines:
                if re.match(r'^1\s+', line):
                    print(f"\n  Attempting to parse first rank 1 line:")
                    print(f"    Line: {line[:100]}")
                    parsed = agent._parse_candidate_line(line)
                    if parsed:
                        print(f"    ✓ Parsed: {parsed}")
                    else:
                        print(f"    ✗ Parse failed")
                    break
    
    print("\n" + "=" * 100)

except Exception as e:
    import traceback
    print(f"ERROR: {e}")
    traceback.print_exc()
