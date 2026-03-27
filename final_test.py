#!/usr/bin/env python3
"""Simple direct test of the query."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

# Change DEMO_MODE to False to use real LLM
import pipeline.config as config
config.DEMO_MODE = False

from pipeline.agent import ElectionAgent

agent = ElectionAgent()

print("\n" * 2)
print("=" * 80)
print("DIRECT TEST: Kumarabalayam → Kumarapalayam")
print("=" * 80)

location = "Kumarabalayam"
print(f"\nInput: '{location}'")

# Test 1: Best match
print("\n[TEST 1] _get_best_constituency_match")
match, conf = agent._get_best_constituency_match(location)
print(f"Result: '{match}' ({conf:.1%} confidence)")
print(f"Is kumarapalayam? {match.lower() == 'kumarapalayam'}")

# Test  2: Levenshtein
print("\n[TEST 2] _levenshtein_distance")
distance = agent._levenshtein_distance(location.lower(), "kumarapalayam")
print(f"Distance: {distance} (0=exact, 1=1-char different)")

# Test 3: Levenshtein to all that start with 'kumar'
print("\n[TEST 3] Distance to all 'kumar*' constituencies:")
for c in agent.KNOWN_CONSTITUENCIES:
    if c.startswith('kumar'):
        d = agent._levenshtein_distance(location.lower(), c.lower())
        print(f"  {location} → {c}: distance={d}")

# Test 4: Check if kumarapalayam is in KNOWN_CONSTITUENCIES
print(f"\n[TEST 4] 'kumarapalayam' in KNOWN_CONSTITUENCIES?")
print(f"Answer: {'kumarapalayam' in agent.KNOWN_CONSTITUENCIES}")

# Test 5: Database search
print(f"\n[TEST 5] Database search for 'kumarapalayam'")
results = agent.rag_tools.search_election_db("kumarapalayam")
print(f"Results: {len(results)} chunks found")
if results:
    print(f"First result preview: {results[0].content[:100]}...")

print("\n" + "=" * 80)
