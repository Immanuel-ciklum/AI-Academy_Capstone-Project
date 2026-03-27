#!/usr/bin/env python3
"""Complete diagnostic of the Kumarabalayam pipeline."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from pipeline.agent import ElectionAgent

agent = ElectionAgent()

print("=" * 80)
print("COMPLETE PIPELINE DIAGNOSTIC")
print("=" * 80)

question = "Who won in Kumarabalayam?"

# STEP 1: Location extraction
print(f"\n[STEP 1] Location Extraction")
print("-" * 80)
location = agent._extract_location(question)
print(f"Question: '{question}'")
print(f"Extracted location: '{location}'")
print(f"✓ PASS" if location else "✗ FAIL")

# STEP 2: Fuzzy matching / best match
print(f"\n[STEP 2] Best Match Correction")
print("-" * 80)
best_match, confidence = agent._get_best_constituency_match(location)
print(f"Input: '{location}'")
print(f"Best match: '{best_match}'")
print(f"Confidence: {confidence:.1%}")
print(f"Is kumarapalayam? {best_match.lower() == 'kumarapalayam'}")
if best_match.lower() != 'kumarapalayam':
    print(f"✗ PROBLEM: Matched to '{best_match}' instead of 'kumarapalayam'")

# STEP 3: Query correction (pre-search)
print(f"\n[STEP 3] Query Correction")
print("-" * 80)
import re
if best_match and best_match.lower() != location.lower():
    corrected_query = re.sub(
        re.escape(location),
        best_match,
        question,
        flags=re.IGNORECASE
    )
    print(f"Original: '{question}'")
    print(f"Corrected: '{corrected_query}'")
else:
    print(f"No correction needed")
    corrected_query = question

# STEP 4: Database search
print(f"\n[STEP 4] Database Search")
print("-" * 80)
chunks = agent.rag_tools.search_election_db(corrected_query)
print(f"Retrieved {len(chunks)} chunks")
if chunks:
    print(f"First chunk preview:")
    content = chunks[0].content if hasattr(chunks[0], 'content') else str(chunks[0])
    print(f"  {content[:150]}...")

# STEP 5: Factual answer building
print(f"\n[STEP 5] Factual Answer Building")
print("-" * 80)
factual = agent._build_factual_answer_from_chunks(question, chunks)
if factual:
    print(f"✓ Generated factual answer:")
    print(f"  {factual[:200]}...")
else:
    print(f"✗ FAIL: _build_factual_answer_from_chunks returned EMPTY")
    print(f"  This is why generic LLM answer is being returned!")
    
    # Debug why
    print(f"\n[DEBUG] Why did factual answer fail?")
    question_lower = question.lower()
    is_winner = 'who won' in question_lower or 'winner' in question_lower
    print(f"  Is winner query? {is_winner}")
    print(f"  Number of chunks: {len(chunks)}")
    
    if chunks:
        merged = "\n".join(c.content if hasattr(c, 'content') else str(c) for c in chunks)
        for test_loc in [location, best_match, 'kumarapalayam', 'kumbakonam']:
            pattern = f"Constituency.*{test_loc}"
            has_pattern = bool(__import__('re').search(pattern, merged, re.IGNORECASE | re.DOTALL))
            print(f"  Pattern 'Constituency.*{test_loc}' found? {has_pattern}")

print("\n" + "=" * 80)
