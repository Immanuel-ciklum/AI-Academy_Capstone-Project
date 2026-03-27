#!/usr/bin/env python3
"""Check what constituency Kumarabalayam is being matched to."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from pipeline.agent import ElectionAgent

agent = ElectionAgent()

location = "Kumarabalayam"

print("=" * 80)
print(f"Testing: What does '{location}' match to?")
print("=" * 80)

# Test the best match function
match, confidence = agent._get_best_constituency_match(location)

print(f"\nInput: '{location}'")
print(f"Best Match: '{match}'")
print(f"Confidence: {confidence:.1%}")
print(f"\nIs it 'kumarapalayam'? {match.lower() == 'kumarapalayam'}")
print(f"Is it 'kumbakonam'? {match.lower() == 'kumbakonam'}")

# Calculate distances to all similar candidates
print(f"\n[Checking distances to similar names]")
candidates = ["kumarapalayam", "kumbakonam", "kunnam", "kangayam", "karur"]

for candidate in candidates:
    dist = agent._levenshtein_distance(location.lower(), candidate)
    print(f"  {location.lower():15} → {candidate:15} = distance {dist}")

# Show which one is actually closest
print(f"\n[Finding closest match from ALL 234]")
distances = []
for const in agent.KNOWN_CONSTITUENCIES:
    dist = agent._levenshtein_distance(location.lower(), const)
    distances.append((const, dist))

# Sort by distance
distances.sort(key=lambda x: x[1])

print(f"\nTop 5 closest matches:")
for i, (const, dist) in enumerate(distances[:5], 1):
    print(f"  {i}. {const:20} (distance: {dist})")

print("\n" + "=" * 80)
