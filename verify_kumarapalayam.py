#!/usr/bin/env python3
"""Verify kumarapalayam exists and test the complete flow."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from pipeline.agent import ElectionAgent

agent = ElectionAgent()

print("=" * 80)
print("VERIFICATION: Is 'kumarapalayam' in KNOWN_CONSTITUENCIES?")
print("=" * 80)

# Check if kumarapalayam is in the list
is_in_list = "kumarapalayam" in agent.KNOWN_CONSTITUENCIES
print(f"\n'kumarapalayam' in KNOWN_CONSTITUENCIES: {is_in_list}")

if not is_in_list:
    print("\n✗ CRITICAL ISSUE: 'kumarapalayam' is NOT in the constituencies list!")
    print("\nSearching for similar names...")
    for c in agent.KNOWN_CONSTITUENCIES:
        if "kumar" in c.lower():
            print(f"  - {c}")
    sys.exit(1)

# Test Levenshtein distance
print(f"\n[Levenshtein Distance Test]")
distance = agent._levenshtein_distance("kumarabalayam", "kumarapalayam")
print(f"Distance between 'kumarabalayam' and 'kumarapalayam': {distance}")

# Test best match
print(f"\n[Best Match Test]")
match, conf = agent._get_best_constituency_match("Kumarabalayam")
print(f"Input: 'Kumarabalayam'")
print(f"Best match: '{match}'")
print(f"Confidence: {conf:.1%}")
print(f"Correct? {match.lower() == 'kumarapalayam'}")

# Test with exact database search
print(f"\n[Database Search Test]")
results = agent.rag_tools.search_election_db("kumarapalayam")
print(f"Search for 'kumarapalayam': {len(results)} results")
if results:
    print(f"First result: {results[0].content[:100]}...")
else:
    print("✗ NO RESULTS - Database may not have Kumarapalayam data!")

print("\n" + "=" * 80)
