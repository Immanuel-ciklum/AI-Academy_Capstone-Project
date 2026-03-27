#!/usr/bin/env python3
"""Lightweight diagnostic - test only fuzzy matching logic."""

# Test Levenshtein distance
def levenshtein_distance(s1: str, s2: str) -> int:
    s1, s2 = s1.lower(), s2.lower()
    if not s1:
        return len(s2)
    if not s2:
        return len(s1)
    
    m, n = len(s1), len(s2)
    dp = {}
    
    for i in range(m + 1):
        dp[(i, 0)] = i
    for j in range(n + 1):
        dp[(0, j)] = j
    
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if s1[i - 1] == s2[j - 1]:
                dp[(i, j)] = dp[(i - 1, j - 1)]
            else:
                dp[(i, j)] = 1 + min(dp[(i - 1, j)], dp[(i, j - 1)], dp[(i - 1, j - 1)])
    
    return dp[(m, n)]

# Known constituencies
KNOWN_CONSTITUENCIES = {
    "kumarapalayam", "kumbakonam", "kaniyakumari", "kancheepuram", "karaikudi", 
    "karur", "kanniyakumari", "kangayam", "kadayanallur", # K-names
}

print("=" * 80)
print("LIGHTWEIGHT FUZZY MATCHING TEST")
print("=" * 80)

# Test case
test_input = "Kumarabalayam"
print(f"\nInput: '{test_input}'")
print(f"Looking for closest match among: {', '.join(sorted(KNOWN_CONSTITUENCIES))}\n")

matches = []
for constituency in KNOWN_CONSTITUENCIES:
    distance = levenshtein_distance(test_input, constituency)
    matches.append((distance, constituency))
    print(f"  Distance to '{constituency}': {distance}")

matches.sort(key=lambda x: x[0])
best_distance, best_match = matches[0]

print(f"\n✓ BEST MATCH: '{best_match}' (distance: {best_distance})")
if best_match.lower() == "kumarapalayam":
    print("✓ CORRECT: Correctly matched to 'kumarapalayam'")
else:
    print(f"✗ ERROR: Matched to '{best_match}' instead of 'kumarapalayam'")

# Calculate confidence
if best_distance == 0:
    confidence = 1.0
elif best_distance == 1:
    confidence = 0.95
elif best_distance == 2:
    confidence = 0.85
else:
    confidence = 0.70

print(f"  Confidence: {confidence:.0%}")

print("\n" + "=" * 80)
