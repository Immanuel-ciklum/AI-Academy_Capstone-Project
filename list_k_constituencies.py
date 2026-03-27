#!/usr/bin/env python3
"""Show all constituencies starting with K."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from pipeline.agent import ElectionAgent

agent = ElectionAgent()

print("=" * 70)
print("ALL CONSTITUENCIES STARTING WITH 'K'")
print("=" * 70)

k_constituencies = [c for c in agent.KNOWN_CONSTITUENCIES if c.startswith('k')]
print(f"\nTotal: {len(k_constituencies)}\n")

for c in sorted(k_constituencies):
    print(f"  • {c}")

print("\n" + "=" * 70)
print("LOOKING FOR 'KUMARAPALAYAM' OR SIMILAR")
print("=" * 70)

for c in sorted(k_constituencies):
    if 'kumarap' in c or 'kumarab' in c or 'kumara' in c:
        print(f"  ✓ {c}")

print("\n" + "=" * 70)
