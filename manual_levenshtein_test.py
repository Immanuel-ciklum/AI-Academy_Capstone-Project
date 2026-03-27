#!/usr/bin/env python3
"""Manually test Levenshtein distance for Kumarabalayam."""

def levenshtein(s1, s2):
    """Manual implementation for testing."""
    if len(s1) < len(s2):
        return levenshtein(s2, s1)
    
    if len(s2) == 0:
        return len(s1)
    
    previous_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    
    return previous_row[-1]

s1 = "kumarabalayam"
s2 = "kumarapalayam"

print("=" * 70)
print(f"Computing Levenshtein distance")
print("=" * 70)
print(f"\nString 1: '{s1}' (len={len(s1)})")
print(f"String 2: '{s2}' (len={len(s2)})")

# Show character-by-character comparison
print(f"\nCharacter comparison:")
print(f"{'Pos':4} {'S1':4} {'S2':4} {'Match?':10}")
print("-" * 22)
for i in range(max(len(s1), len(s2))):
    c1 = s1[i] if i < len(s1) else "-"
    c2 = s2[i] if i < len(s2) else "-"
    match = "✓" if c1 == c2 else "✗"
    print(f"{i:4} {c1:4} {c2:4} {match:10}")

# Calculate distance
distance = levenshtein(s1, s2)

print(f"\nLevenshtein distance: {distance}")
print(f"Expected: 1 (single substitution at position 6: b→p)")

if distance == 1:
    print("\n✓ CORRECT: Distance is 1")
else:
    print(f"\n✗ WRONG: Distance is {distance}, expected 1")

print("\n" + "=" * 70)
