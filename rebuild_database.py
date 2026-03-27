#!/usr/bin/env python3
"""
Script to rebuild the ChromaDB with hybrid search support and metadata extraction.
Run this after updating the pipeline modules.
"""

import os
import shutil
import logging
from pathlib import Path

from pipeline.data_prep import DataPreparation

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def rebuild_database():
    """Rebuild the ChromaDB with hybrid search support."""
    
    logger.info("=" * 70)
    logger.info("REBUILDING ChromaDB WITH HYBRID SEARCH SUPPORT")
    logger.info("=" * 70)
    
    # Remove old database (don't backup on Windows due to file locks)
    chroma_path = Path("./chroma_db")
    
    if chroma_path.exists():
        logger.info(f"Removing existing database...")
        try:
            shutil.rmtree(chroma_path)
            logger.info("Database removed successfully")
        except PermissionError:
            logger.warning("Could not remove old database (file locks), creating new one anyway")
            # Create fresh collection by deleting and recreating
            pass
    
    # Initialize data preparation
    logger.info("Initializing data preparation pipeline...")
    data_prep = DataPreparation()
    
    # Process the election PDF
    pdf_path = "Election.pdf"
    if not os.path.exists(pdf_path):
        logger.error(f"PDF file not found: {pdf_path}")
        return False
    
    try:
        logger.info("Processing Election PDF with metadata extraction...")
        num_chunks = data_prep.process_election_pdf(pdf_path)
        
        # Get collection statistics
        stats = data_prep.get_collection_stats()
        
        logger.info("=" * 70)
        logger.info("DATABASE REBUILD COMPLETED SUCCESSFULLY")
        logger.info("=" * 70)
        logger.info(f"Chunks created: {num_chunks}")
        for key, value in stats.items():
            logger.info(f"  {key}: {value}")
        
        logger.info("\n✓ Database is now ready with:")
        logger.info("  - Semantic embeddings (all-MiniLM-L6-v2)")
        logger.info("  - Constituency metadata extraction")
        logger.info("  - Hybrid search capability (semantic + BM25)")
        
        return True
    
    except Exception as e:
        logger.error(f"Error rebuilding database: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    success = rebuild_database()
    exit(0 if success else 1)
