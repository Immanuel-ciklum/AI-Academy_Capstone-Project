#!/usr/bin/env python
"""Rebuild election database from scratch."""

import os
import shutil
from pipeline.data_prep import DataPreparation

# Delete existing database
db_path = "./chroma_db"
if os.path.exists(db_path):
    shutil.rmtree(db_path)
    print(f"Deleted existing database at {db_path}")

# Rebuild
print("Starting database rebuild...")
dp = DataPreparation()
dp.process_election_pdf("election.pdf")
print("\nDatabase rebuild completed successfully!")

# Verify
from pipeline.rag_tools import get_rag_tools
rag = get_rag_tools()
chunks = rag.search_election_db("singanallur")
print(f"Verification: Found {len(chunks)} chunks for Singanallur")
