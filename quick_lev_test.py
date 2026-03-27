"""Quick test of Levenshtein distance"""

def lev(s1, s2):
    if len(s1) < len(s2):
        return lev(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        curr = [i + 1]
        for j, c2 in enumerate(s2):
            curr.append(min(prev[j+1]+1, curr[j]+1, prev[j]+(c1!=c2)))
        prev = curr
    return prev[-1]

# Test
s1 = "kumarabalayam"
s2 = "kumarapalayam"
d = lev(s1, s2)

with open("lev_result.txt", "w") as f:
    f.write(f"Distance from '{s1}' to '{s2}': {d}\n")
    f.write(f"Match if distance <= 2: {d <= 2}\n")

print(f"Result written to lev_result.txt")
