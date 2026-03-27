"""
Configuration module for the TN Election Results - 2021 system.
Manages API keys, model parameters, and chunking strategies.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file (force reload to get latest)
load_dotenv(override=True)

# ============================================================================
# LLM Configuration
# ============================================================================
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

# Also set as environment variable for LangChain to pick up
if GOOGLE_API_KEY:
    os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY
MODEL_NAME = "gemini-1.5-flash"  # Fast, efficient Gemini model
TEMPERATURE = 0.2  # Lower for more consistent reflection
DEMO_MODE = True  # ⚠️ TEMPORARY: Set to False once API key is validated

# ============================================================================
# RAG Configuration
# ============================================================================
CHROMA_DB_PATH = "./chroma_db"
COLLECTION_NAME = "election_documents"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# ============================================================================
# Chunking Strategy
# ============================================================================
CHUNK_SIZE = 1000  # Characters per chunk
CHUNK_OVERLAP = 200  # Overlap to preserve context

# ============================================================================
# Retrieval Configuration
# ============================================================================
NUM_RETRIEVED_CHUNKS = 5  # Top-k results from vector search
SIMILARITY_THRESHOLD = 0.3  # Minimum similarity score

# ============================================================================
# Reflection Configuration
# ============================================================================
REFLECTION_MODE = "llm_judge"  # "llm_judge" or "rule_based"
MAX_REFLECTION_ITERATIONS = 3  # Max attempts to refine answer
