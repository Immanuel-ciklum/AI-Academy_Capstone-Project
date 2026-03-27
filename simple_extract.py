"""
Direct extraction of constituencies from PDF using pdfplumber.
"""
import pdfplumber
import re
from collections import defaultdict

PDF_PATH = "Election.pdf"

# Current system constituencies
CURRENT = {
    "maduravoyal", "avadi", "arani", "sholinghur", "thuraiyur",
    "tiruttani", "vedaranyam", "pattukottai", "sivaganga", "ariyalur",
    "salem", "erode", "nilgiris", "coimbatore", "tiruppur",
    "kanniyakumari", "nagercoil", "neyyattinkara", "trivandrum", "pathanamthitta",
    "alappuzha", "kottayam", "idukki", "thrissur", "malappuram",
    "kozhikode", "wayanad", "kannur", "kasaragod", "kota",
    "palani", "thondamuthur", "singanallur", "neyveli"
}

print("Opening PDF...")
with pdfplumber.open(PDF_PATH) as pdf:
    print(f"Total pages: {len(pdf.pages)}")
    
    # Extract all text
    all_text = ""
    for page in pdf.pages:
        text = page.extract_text()
        if text:
            all_text += text + "\n"

# Look for constituency patterns - they typically appear as chapter/section headers
# In the PDF, constituency name likely appears on its own line or with specific formatting

lines = all_text.split('\n')
potential_constituencies = defaultdict(int)

for line in lines:
    line = line.strip()
    
    # Line must be reasonable length and contain only letters/spaces/hyphens
    if len(line) > 3 and len(line) < 50:
        if re.match(r'^[a-zA-Z\s\-()\.]+$', line):
            # Check if it contains digits in the line (likely a section break)
            lower_line = line.lower()
            
            # Filter out common non-constituency words
            if not any(word in lower_line for word in [
                'total', 'votes', 'election', 'commission', 'constitution',
                'candidate', 'received', 'polled', 'electors', 'constituency code',
                'casting', 'rejected', 'invalid', 'assembly', 'constituencies',
                'election commission', 'results', 'victory', 'margin', 'page',
                'electors', 'address', 'name', 'serial'
            ]):
                potential_constituencies[lower_line] += 1

# Filter: Keep those that appear at least once (are likely to be constituency names)
candidates = {k: v for k, v in potential_constituencies.items() if v >= 1}

print(f"\nFound {len(candidates)} potential constituency names in PDF")
print("\nTop candidates (sorted by frequency):")

sorted_candidates = sorted(candidates.items(), key=lambda x: x[1], reverse=True)
for name, count in sorted_candidates[:50]:
    status = "✓ IN SYSTEM" if name in CURRENT else "✗ MISSING"
    print(f"{status:15} [{count:2}x] {name}")

print(f"\n{'='*60}")
print(f"ANALYSIS:")
print(f"Current system: {len(CURRENT)} constituencies")
print(f"Potential from PDF: {len(candidates)} names")

missing = set(candidates.keys()) - CURRENT
in_system = set(candidates.keys()) & CURRENT

print(f"\nMissing from system: {len(missing)}")
if missing:
    print("Missing constituencies:")
    for c in sorted(missing):
        print(f"  - {c}")

print(f"\nAlready in system: {len(in_system)}")

# Save all candidates
with open("pdf_extracted_candidates.txt", 'w') as f:
    for name in sorted(candidates.keys()):
        f.write(name + '\n')

print(f"\n✓ Saved all candidates to pdf_extracted_candidates.txt")
