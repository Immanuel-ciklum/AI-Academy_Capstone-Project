"""
Parse and apply the complete 234 Tamil Nadu constituencies to both files.
Source: Official list from user (update_all_234_constituencies.py)
"""

# Complete list of all 234 Tamil Nadu constituencies
constituencies_text = """Gummidipoondi, Ponneri, Tiruttani, Thiruvallur, Poonamallee, Avadi, Maduravoyal, Ambattur, Madhavaram, Thiruvottiyur, Dr. Radhakrishnan Nagar, Perambur, Kolathur, Villivakkam, Thiru-Vi-Ka-Nagar, Egmore, Royapuram, Harbour, Chepauk-Thiruvallikeni, Thousand Lights, Anna Nagar, Virugampakkam, Saidapet, Thiyagarayanagar, Mylapore, Velachery, Sholinganallur, Alandur, Sriperumbudur, Pallavaram, Tambaram, Chengalpattu, Thiruporur, Cheyyur, Maduranthakam, Uthiramerur, Kancheepuram, Arakkonam, Sholingur, Katpadi, Ranipet, Arcot, Vellore, Anaikattu, Kilvaithinankuppam, Gudiyatham, Vaniyambadi, Ambur, Jolarpet, Tirupattur, Uthangarai, Bargur, Krishnagiri, Veppanahalli, Hosur, Thalli, Denkanikottai, Pappireddippatti, Harur, Palacode, Pennagaram, Dharmapuri, Mettur, Omalur, Edappadi, Sankari, Salem (West), Salem (North), Salem (South), Veerapandi, Yercaud, Omalur, Attur, Gangavalli, Rasipuram, Senthamangalam, Namakkal, Paramathi-Velur, Tiruchengodu, Kumarapalayam, Erode (East), Erode (West), Modakkurichi, Dharapuram, Kangayam, Perundurai, Bhavani, Anthiyur, Gobichettipalayam, Bhavanisagar, Udhagamandalam, Gudalur, Coonoor, Mettupalayam, Avanashi, Tiruppur (North), Tiruppur (South), Palladam, Udumalaipettai, Madathukulam, Kavundampalayam, Coimbatore (North), Coimbatore (South), Singanallur, Kinathukadavu, Pollachi, Valparai, Thondamuthur, Palani, Oddanchatram, Athoor, Nilakkottai, Natham, Dindigul, Vedasandur, Aravakurichi, Karur, Krishnarayapuram, Kulithalai, Manapaarai, Srirangam, Tiruchirappalli (West), Tiruchirappalli (East), Thiruverumbur, Lalgudi, Manachanallur, Musiri, Thuraiyur, Perambalur, Kunnam, Ariyalur, Jayankondam, Tittakudi, Vriddhachalam, Neyveli, Panruti, Cuddalore, Kurinjipadi, Bhuvanagiri, Chidambaram, Kattumannarkoil, Sirkazhi, Mayiladuthurai, Poompuhar, Nagapattinam, Kilvelur, Vedaranyam, Thiruthuraipoondi, Mannargudi, Thiruvarur, Nannilam, Thiruvidaimarudur, Kumbakonam, Papanasam, Thiruvaiyaru, Thanjavur, Orathanadu, Pattukkottai, Peravurani, Gandarvakottai, Viralimalai, Pudukkottai, Thirumayam, Alangudi, Aranthangi, Karaikudi, Tiruppattur, Sivaganga, Manamadurai, Melur, Madurai East, Sholavandan, Madurai North, Madurai South, Madurai Central, Madurai West, Thiruparankundram, Thirumangalam, Usilampatti, Andipatti, Periyakulam, Bodinayakanur, Cumbum, Rajapalayam, Srivilliputhur, Sattur, Sivakasi, Virudhunagar, Aruppukkottai, Tiruchuli, Paramakudi, Tiruvadanai, Ramanathapuram, Mudukulathur, Vilathikulam, Thoothukkudi, Tiruchendur, Srivaikuntam, Ottapidaram, Kovilpatti, Sankarankovil, Vasudevanallur, Kadayanallur, Tenkasi, Alangulam, Tirunelveli, Ambasamudram, Palayamkottai, Nanguneri, Radhapuram, Kanyakumari, Nagercoil, Colachel, Padmanabhapuram, Vilavancode, Killiyoor"""

# Parse and normalize
constituencies = [c.strip().lower() for c in constituencies_text.split(',')]
constituencies = sorted(list(set(constituencies)))  # Remove duplicates and sort

print(f"Total unique constituencies parsed: {len(constituencies)}")
print(f"\nSample (first 10): {constituencies[:10]}")
print(f"Sample (last 10): {constituencies[-10:]}")

# Generate code for agent.py
print("\n" + "="*60)
print("AGENT.PY CODE:")
print("="*60)

agent_code = "    KNOWN_CONSTITUENCIES = {\n"
for i, c in enumerate(constituencies):
    agent_code += f'        "{c}"'
    if i < len(constituencies) - 1:
        agent_code += ","
    agent_code += "\n"
agent_code += "    }"

print(agent_code[:500] + f"\n        ... ({len(constituencies)-5} more) ...")

# Generate code for data_prep.py
print("\n" + "="*60)
print("DATA_PREP.PY CODE:")
print("="*60)

dataprep_code = "        self.constituencies = {\n"
for i, c in enumerate(constituencies):
    dataprep_code += f'            "{c}"'
    if i < len(constituencies) - 1:
        dataprep_code += ","
    dataprep_code += "\n"
dataprep_code += "        }"

print(dataprep_code[:500] + f"\n            ... ({len(constituencies)-5} more) ...")

# Update agent.py
print("\n" + "="*60)
print("APPLYING UPDATES...")
print("="*60)

import re

with open("pipeline/agent.py", "r") as f:
    agent_content = f.read()

# Use a more specific pattern for replacement
old_agent = r'KNOWN_CONSTITUENCIES = \{[^}]+\}'
agent_content_new = re.sub(old_agent, agent_code, agent_content, flags=re.DOTALL)

with open("pipeline/agent.py", "w") as f:
    f.write(agent_content_new)
print(f"✓ Updated pipeline/agent.py with {len(constituencies)} constituencies")

# Update data_prep.py
with open("pipeline/data_prep.py", "r") as f:
    dataprep_content = f.read()

old_dataprep = r'self\.constituencies = \{[^}]+\}'
dataprep_content_new = re.sub(old_dataprep, dataprep_code, dataprep_content, flags=re.DOTALL)

with open("pipeline/data_prep.py", "w") as f:
    f.write(dataprep_content_new)
print(f"✓ Updated pipeline/data_prep.py with {len(constituencies)} constituencies")

print(f"\n✅ COMPLETE!")
print(f"System now supports ALL {len(constituencies)} Tamil Nadu constituencies!")
