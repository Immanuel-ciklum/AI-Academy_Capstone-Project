"""
Compare extracted constituencies from PDF with current hardcoded lists
and generate update scripts.
"""

# Current hardcoded (34)
CURRENT = {
    "maduravoyal", "avadi", "arani", "sholinghur", "thuraiyur",
    "tiruttani", "vedaranyam", "pattukottai", "sivaganga", "ariyalur",
    "salem", "erode", "nilgiris", "coimbatore", "tiruppur",
    "kanniyakumari", "nagercoil", "neyyattinkara", "trivandrum", "pathanamthitta",
    "alappuzha", "kottayam", "idukki", "thrissur", "malappuram",
    "kozhikode", "wayanad", "kannur", "kasaragod", "kota",
    "palani", "thondamuthur", "singanallur", "neyveli"
}

# Read extracted constituencies from PDF
extracted = set()
with open("extracted_constituencies.txt", 'r') as f:
    for line in f:
        line = line.strip().strip('"')
        if line:
            extracted.add(line.lower())

print(f"Current system: {len(CURRENT)}")
print(f"Extracted from PDF: {len(extracted)}")

# Find missing
missing = extracted - CURRENT
in_system = extracted & CURRENT
not_in_pdf = CURRENT - extracted

print(f"\nMatching: {len(in_system)}")
print(f"Missing from system (in PDF): {len(missing)}")
print(f"In system but not in PDF: {len(not_in_pdf)}")

if missing:
    print(f"\nMissing constituencies ({len(missing)}):")
    for c in sorted(missing):
        print(f"  - {c}")

if not_in_pdf:
    print(f"\nIn system but not detected in PDF ({len(not_in_pdf)}):")
    for c in sorted(not_in_pdf):
        print(f"  - {c}")

# Create final combined list
final = sorted(extracted | CURRENT)

print(f"\nFinal combined list: {len(final)} constituencies")

# Generate code
print("\n" + "="*60)
print("PYTHON CODE FOR FILES")
print("="*60)

# For agent.py
agent_code = "    KNOWN_CONSTITUENCIES = {\n"
for i, c in enumerate(final):
    agent_code += f'        "{c}"'
    if i < len(final) - 1:
        agent_code += ","
    agent_code += "\n"
agent_code += "    }"

# For data_prep.py
dataprep_code = "        self.constituencies = {\n"
for i, c in enumerate(final):
    dataprep_code += f'            "{c}"'
    if i < len(final) - 1:
        dataprep_code += ","
    dataprep_code += "\n"
    if i > 0 and (i + 1) % 10 == 0:
        pass  # Just continue, no special formatting needed
dataprep_code += "        }"

print("\nAgent.py code snippet:")
print(agent_code[:500] + "\n        ... (" + str(len(final)-2) + " more) ...\n    }")

print("\nData_prep.py code snippet:")
print(dataprep_code[:500] + "\n            ... (" + str(len(final)-2) + " more) ...\n        }")

# Save to file
with open("final_constituencies_list.txt", 'w') as f:
    for c in final:
        f.write(c + '\n')

print(f"\n✓ Saved final list to final_constituencies_list.txt")
print("\nWill now update both files...")

# Update agent.py
agent_file_path = "pipeline/agent.py"
with open(agent_file_path, 'r') as f:
    agent_content = f.read()

# Find and replace KNOWN_CONSTITUENCIES
import re
pattern = r'KNOWN_CONSTITUENCIES = \{[^}]+\}'
new_code = "KNOWN_CONSTITUENCIES = {\n"
for i, c in enumerate(final):
    new_code += f'        "{c}"'
    if i < len(final) - 1:
        new_code += ","
    new_code += "\n"
new_code += "    }"

agent_content_updated = re.sub(pattern, new_code, agent_content, flags=re.DOTALL)

with open(agent_file_path, 'w') as f:
    f.write(agent_content_updated)

print(f"✓ Updated {agent_file_path}")

# Update data_prep.py
dataprep_file_path = "pipeline/data_prep.py"
with open(dataprep_file_path, 'r') as f:
    dataprep_content = f.read()

# Find and replace self.constituencies
pattern = r'self\.constituencies = \{[^}]+\}'
new_code = "self.constituencies = {\n"
for i, c in enumerate(final):
    new_code += f'            "{c}"'
    if i < len(final) - 1:
        new_code += ","
    new_code += "\n"
new_code += "        }"

dataprep_content_updated = re.sub(pattern, new_code, dataprep_content, flags=re.DOTALL)

with open(dataprep_file_path, 'w') as f:
    f.write(dataprep_content_updated)

print(f"✓ Updated {dataprep_file_path}")

print(f"\n✅ COMPLETE! System now supports {len(final)} constituencies")
