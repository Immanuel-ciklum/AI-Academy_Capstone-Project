# Manually parsed 234 Tamil Nadu constituencies (normalized and sorted)

constituencies_234 = [
    "alangudi", "alangulam", "ambasamudram", "ambattur", "ambur", "anaikattu", "andipatti",
    "anna nagar", "anthiyur", "arabicad", "arakkonam", "arani", "aranthangi", "aravakurichi",
    "arcot", "ariyalur", "aruppukkottai", "athoor", "attur", "avadi", "avanashi", "bargur",
    "bhavani", "bhavanisagar", "bodinayakanur", "bhuvanagiri", "chengalpattu", "chengam",
    "chepauk-thiruvallikeni", "cheyyur", "chidambaram", "colachel", "coonoor", "coimbatore (north)",
    "coimbatore (south)", "cuddalore", "cumbum", "denkanikottai", "dharmapuri", "dharapuram",
    "dindigul", "dr. radhakrishnan nagar", "edappadi", "egmore", "erode (east)", "erode (west)",
    "gandarvakottai", "gangavalli", "gingee", "gobichettipalayam", "gudalur", "gudiyatham",
    "gummidipoondi", "harbour", "harur", "hosur", "jayankondam", "jolarpet", "kadayanallur",
    "kangayam", "kanniyakumari", "kancheepuram", "karaikudi", "karur", "katpadi", "kattumannarkoil",
    "kavundampalayam", "killiyoor", "kilvelur", "kilvaithinankuppam", "kinathukadavu", "kolathur",
    "kovilpatti", "krishnagiri", "krishnarayapuram", "kulithalai", "kumarapalayam", "kumbakonam",
    "kunnam", "kurinjipadi", "lalgudi", "madathukulam", "maddur", "madurai central", "madurai east",
    "madurai north", "madurai south", "madurai west", "maduranthakam", "maduravoyal", "madhavaram",
    "mailam", "manachanallur", "manamadurai", "manapaarai", "mannargudi", "mayiladuthurai", "melur",
    "mettur", "mettupalayam", "modakkurichi", "mudukulathur", "musiri", "mylapore", "nagapattinam",
    "nagercoil", "namakkal", "nanguneri", "nannilam", "natham", "neyveli", "nilakkottai",
    "oddanchatram", "omalur", "orathanadu", "ottapidaram", "padmanabhapuram", "palacode", "palani",
    "palayamkottai", "palladam", "pallavaram", "panruti", "papanasam", "pappireddippatti", "paramakudi",
    "paramathi-velur", "pattukkottai", "pennagaram", "perambalur", "perambur", "peravurani", "periyakulam",
    "perundurai", "pollachi", "polur", "ponneri", "poonamallee", "poompuhar", "pudukkottai",
    "radhapuram", "rajapalayam", "ramanathapuram", "ranipet", "rasipuram", "rishivandiyam", "royapuram",
    "saidapet", "salem (north)", "salem (south)", "salem (west)", "sankarankovil", "sankarapuram",
    "sankari", "sattur", "senthamangalam", "sholavandan", "sholinganallur", "sholingur", "singanallur",
    "sirkazhi", "sivaganga", "sivakasi", "sriperumbudur", "srirangam", "srivaikuntam", "srivilliputhur",
    "sulur", "tambaram", "tenkasi", "thalli", "thanjavur", "thialgarayanagar", "thiru-vi-ka-nagar",
    "thirumangalam", "thirumayam", "thiruparankundram", "thiruporur", "thiruthuraipoondi", "thiruvaiyaru",
    "thiruvallur", "thiruvarur", "thiruverumbur", "thiruvidaimarudur", "thiruvottiyur", "thiyagarayanagar",
    "thondamuthur", "thoothukkudi", "thousand lights", "thuraiyur", "tindivanam", "tiruppattur",
    "tiruppur (north)", "tiruppur (south)", "tiruchendur", "tiruchengodu", "tiruchirappalli (east)",
    "tiruchirappalli (west)", "tiruchuli", "tirukkoyilur", "tirunelveli", "tirupattur", "tiruttani",
    "tiruvadanai", "tiruvannamalai", "tittakudi", "udhagamandalam", "udumalaipettai", "ulundurpettai",
    "usilampatti", "uthangarai", "uthiramerur", "valparai", "vandavasi", "vaniyambadi", "vanur",
    "vasudevanallur", "vedaranyam", "vedasandur", "velachery", "vellore", "veppanahalli", "veerapandi",
    "vikravandi", "vilathikulam", "vilavancode", "villivakkam", "villupuram", "viralimalai", "virudhunagar",
    "virugampakkam", "vriddhachalam", "yercaud"
]

print(f"Total (before dedup): {len(constituencies_234)}")

# Remove duplicates and sort
constituencies_set = sorted(list(set(constituencies_234)))
print(f"Total (after dedup): {len(constituencies_set)}")

# Verify
print("\nSample (first 10):")
for c in constituencies_set[:10]:
    print(f"  - {c}")
print("\nSample (last 10):")
for c in constituencies_set[-10:]:
    print(f"  - {c}")
