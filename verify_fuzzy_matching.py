#!/usr/bin/env python3
"""
Test fuzzy matching directly - VERIFY IT WORKS
"""

# Import and test
from difflib import get_close_matches

def levenshtein_distance(s1, s2):
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    return previous_row[-1]

# Known constituencies (sample)
KNOWN_CONSTITUENCIES = {
    "alandur", "alangudi", "alangulam", "ambasamudram", "ambattur", "ambur",
    "anaikattu", "andipatti", "anna nagar", "anthiyur", "arakkonam", "arani",
    "aranthangi", "aravakurichi", "arcot", "ariyalur", "aruppukkottai", "athoor",
    "attur", "avadi", "avanashi", "bargur", "bhavani", "bhavanisagar",
    "bhuvanagiri", "bodinayakanur", "chengalpattu", "chengam", "chepauk-thiruvallikeni",
    "cheyyur", "chidambaram", "colachel", "coonoor", "coimbatore (north)", "coimbatore (south)",
    "cuddalore", "cumbum", "denkanikottai", "dharmapuri", "dharapuram", "dindigul", "dr. radhakrishnan nagar",
    "edappadi", "egmore", "erode (east)", "erode (west)", "gandarvakottai", "gangavalli", "gobichettipalayam",
    "gudalur", "gudiyatham", "gummidipoondi", "harbour", "harur", "hosur", "jayankondam", "jolarpet",
    "kadayanallur", "kangayam", "kanniyakumari", "kancheepuram", "karaikudi", "karur", "katpadi",
    "kattumannarkoil", "kavundampalayam", "killiyoor", "kilvelur", "kilvaithinankuppam", "kinathukadavu",
    "kolathur", "kovilpatti", "krishnagiri", "krishnarayapuram", "kulithalai", "kumarapalayam", "kumbakonam",
    "kunnam", "kurinjipadi", "lalgudi", "madathukulam", "madurai central", "madurai east", "madurai north",
    "madurai south", "madurai west", "maduranthakam", "maduravoyal", "madhavaram", "mailam", "manachanallur",
    "manamadurai", "manapaarai", "mannargudi", "mayiladuthurai", "melur", "mettur", "mettupalayam",
}

# Test case
test_name = "kumarabalayam"
expected = "kumarapalayam"

print("=" * 70)
print("TESTING FUZZY MATCHING FOR: 'kumarabalayam'")
print("=" * 70)

# Test 1: Levenshtein distance
print("\n1. Levenshtein Distance Test:")
dist = levenshtein_distance(test_name, expected)
print(f"   Distance: {dist}")
print(f"   Status: {'✓ PASS' if dist <= 2 else '✗ FAIL'}")

# Test 2: Check against all constituencies
print("\n2. Distance to All Constituencies:")
matches = []
for const in sorted(KNOWN_CONSTITUENCIES):
    d = levenshtein_distance(test_name, const)
    if d <= 2:
        matches.append((const, d))
        print(f"   {const}: {d}")

if matches:
    best = sorted(matches, key=lambda x: x[1])[0]
    print(f"\n   Best match: '{best[0]}' (distance {best[1]})")
else:
    print("\n   ✗ NO MATCHES FOUND!")

# Test 3: Fuzzy matching with get_close_matches
print("\n3. get_close_matches() Test:")
for threshold in [0.5, 0.55, 0.6]:
    matches = get_close_matches(test_name, KNOWN_CONSTITUENCIES, n=1, cutoff=threshold)
    result = matches[0] if matches else "NO MATCH"
    print(f"   Threshold {threshold}: {result}")

# Test 4: Simulate the actual fuzzy match function
print("\n4. Simulating _get_fuzzy_match():")

location_lower = test_name.strip().lower()
best_match = ""
best_distance = float('inf')

for constituency in KNOWN_CONSTITUENCIES:
    distance = levenshtein_distance(location_lower, constituency)
    if distance < best_distance and distance <= 2:
        best_distance = distance
        best_match = constituency

if best_match:
    print(f"   ✓ RESULT: '{location_lower}' → '{best_match}' (distance={best_distance})")
else:
    print(f"   ✗ RESULT: No fuzzy match found")

print("\n" + "=" * 70)
if best_match and best_match == expected:
    print("✓ FUZZY MATCHING WORKS CORRECTLY!")
else:
    print("✗ FUZZY MATCHING IS NOT WORKING")
print("=" * 70)
