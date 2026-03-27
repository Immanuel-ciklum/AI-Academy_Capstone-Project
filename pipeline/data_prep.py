"""
Data preparation module for the TN Election Results - 2021 system.
Handles PDF parsing, semantic chunking, and ChromaDB initialization.
"""

import os
import logging
from typing import List, Dict, Any, Optional, Set
from pathlib import Path
import re

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

import chromadb
from sentence_transformers import SentenceTransformer

from .config import (
    CHROMA_DB_PATH,
    COLLECTION_NAME,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    EMBEDDING_MODEL,
)
from .state_schema import DocumentChunk

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataPreparation:
    """Handles data ingestion, chunking, and vector storage."""
    
    def __init__(self):
        """Initialize the data preparation pipeline."""
        self.chunk_size = CHUNK_SIZE
        self.chunk_overlap = CHUNK_OVERLAP
        self.chroma_path = CHROMA_DB_PATH
        self.collection_name = COLLECTION_NAME
        
        # Initialize embedding model
        logger.info(f"Loading embedding model: {EMBEDDING_MODEL}")
        self.embedding_model = SentenceTransformer(EMBEDDING_MODEL)
        
        # Initialize ChromaDB client
        self._init_chromadb()
        
        # Common Tamil Nadu constituencies
        self.constituencies = {
            "alangudi", "alangulam", "ambasamudram", "ambattur", "ambur", "anaikattu", "andipatti",
            "anna nagar", "anthiyur", "arakkonam", "arani", "aranthangi", "aravakurichi", "arcot",
            "ariyalur", "aruppukkottai", "athoor", "attur", "avadi", "avanashi", "bargur", "bhavani",
            "bhavanisagar", "bhuvanagiri", "bodinayakanur", "chengalpattu", "chengam", "chepauk-thiruvallikeni",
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
            "modakkurichi", "mudukulathur", "musiri", "mylapore", "nagapattinam", "nagercoil", "namakkal",
            "nanguneri", "nannilam", "natham", "neyveli", "nilakkottai", "oddanchatram", "omalur", "orathanadu",
            "ottapidaram", "padmanabhapuram", "palacode", "palani", "palayamkottai", "palladam", "pallavaram",
            "panruti", "papanasam", "pappireddippatti", "paramakudi", "paramathi-velur", "pattukkottai", "pennagaram",
            "perambalur", "perambur", "peravurani", "periyakulam", "perundurai", "pollachi", "polur", "ponneri",
            "poonamallee", "poompuhar", "pudukkottai", "radhapuram", "rajapalayam", "ramanathapuram", "ranipet",
            "rasipuram", "royapuram", "saidapet", "salem (north)", "salem (south)", "salem (west)", "sankarankovil",
            "sankarapuram", "sankari", "sattur", "senthamangalam", "sholavandan", "sholinganallur", "sholingur",
            "singanallur", "sirkazhi", "sivaganga", "sivakasi", "sriperumbudur", "srirangam", "srivaikuntam",
            "srivilliputhur", "sulur", "tambaram", "tenkasi", "thalli", "thanjavur", "thiru-vi-ka-nagar",
            "thirumangalam", "thirumayam", "thiruparankundram", "thiruporur", "thiruthuraipoondi", "thiruvaiyaru",
            "thiruvallur", "thiruvarur", "thiruverumbur", "thiruvidaimarudur", "thiruvottiyur", "thiyagarayanagar",
            "thondamuthur", "thoothukkudi", "thousand lights", "thuraiyur", "tindivanam", "tiruppattur",
            "tiruppur (north)", "tiruppur (south)", "tiruchendur", "tiruchengodu", "tiruchirappalli (east)",
            "tiruchirappalli (west)", "tiruchuli", "tirunelveli", "tirupattur", "tiruttani", "tiruvadanai",
            "tiruvannamalai", "tittakudi", "udhagamandalam", "udumalaipettai", "usilampatti", "uthangarai",
            "uthiramerur", "valparai", "vandavasi", "vaniyambadi", "vanur", "vasudevanallur", "vedaranyam",
            "vedasandur", "velachery", "vellore", "veppanahalli", "veerapandi", "vikravandi", "vilathikulam",
            "vilavancode", "villivakkam", "villupuram", "viralimalai", "virudhunagar", "virugampakkam", "vriddhachalam",
            "yercaud"
        }
    
    def _init_chromadb(self):
        """Initialize ChromaDB client and collection."""
        logger.info(f"Initializing ChromaDB at {self.chroma_path}")
        os.makedirs(self.chroma_path, exist_ok=True)
        
        # Use new ChromaDB API (v1.5+)
        self.client = chromadb.PersistentClient(path=self.chroma_path)
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        logger.info(f"Collection '{self.collection_name}' initialized")
    
    def _extract_constituency_metadata(self, text: str) -> Dict[str, Any]:
        """
        Extract constituency and candidate information from text chunk.
        
        Args:
            text: Text chunk to analyze
            
        Returns:
            Dictionary with extracted metadata
        """
        metadata = {}
        
        # Try to find mentioned constituencies
        mentioned_constituencies = []
        for constituency in self.constituencies:
            if constituency.lower() in text.lower():
                mentioned_constituencies.append(constituency.title())
        
        if mentioned_constituencies:
            metadata["constituencies"] = ",".join(mentioned_constituencies)
        
        # Try to extract candidate names (patterns like "Name - Party Affiliation")
        candidate_pattern = r'([A-Za-z\s]+)\s*[-–]\s*([A-Z]{2,})\s*,\s*(\d+\.?\d*%)'
        candidates = re.findall(candidate_pattern, text)
        if candidates:
            candidate_list = [f"{name.strip()} ({party.strip()})" for name, party, _ in candidates]
            metadata["candidates"] = ",".join(candidate_list[:3])  # Store top 3
        
        return metadata
    
    def parse_pdf(self, pdf_path: str) -> str:
        """
        Parse PDF file and extract text from all pages with per-page error handling.
        Uses a simple page-by-page approach with fallbacks.

        Args:
            pdf_path: Path to the PDF file

        Returns:
            Concatenated text with page markers
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        text = ""
        num_pages = 0
        
        # Try pdfplumber first
        if pdfplumber:
            try:
                import signal
                
                with pdfplumber.open(pdf_path) as pdf:
                    num_pages = len(pdf.pages)
                    logger.info(f"PDF has {num_pages} pages (pdfplumber)")
                    
                    for page_num in range(num_pages):
                        try:
                            page = pdf.pages[page_num]
                            page_text = page.extract_text()
                            if not page_text:
                                page_text = "[NO TEXT]"
                        except KeyboardInterrupt:
                            logger.warning(f"Page {page_num + 1}: Interrupted")
                            page_text = "[SKIPPED]"
                        except:
                            logger.warning(f"Page {page_num + 1}: Failed")
                            page_text = "[FAILED]"
                        
                        text += f"\n[Page {page_num + 1}]\n{page_text}"
                        if (page_num + 1) % 10 == 0:
                            logger.info(f"Processed {page_num + 1}/{num_pages} pages")
                
                logger.info(f"PDF extraction complete: {len(text)} chars")
                return text if text.strip() else "[EMPTY PDF]"
            except Exception as e:
                logger.warning(f"pdfplumber failed: {type(e).__name__}, using fallback")
        
        # Fallback to pypdf
        if PdfReader:
            try:
                reader = PdfReader(pdf_path)
                num_pages = len(reader.pages)
                logger.info(f"PDF has {num_pages} pages (pypdf fallback)")
                
                for page_num in range(num_pages):
                    try:
                        page_text = reader.pages[page_num].extract_text() or "[NO TEXT]"
                    except KeyboardInterrupt:
                        logger.warning(f"Page {page_num + 1}: Interrupted")
                        page_text = "[SKIPPED]"
                    except:
                        logger.warning(f"Page {page_num + 1}: Failed")
                        page_text = "[FAILED]"
                    
                    text += f"\n[Page {page_num + 1}]\n{page_text}"
                    if (page_num + 1) % 10 == 0:
                        logger.info(f"Processed {page_num + 1}/{num_pages} pages")
                
                return text if text.strip() else "[EMPTY PDF]"
            except Exception as e:
                logger.error(f"pypdf also failed: {e}")
        
        raise RuntimeError("Cannot extract PDF text - no working PDF library")
    
    def chunk_text(self, text: str, metadata: Dict[str, Any] = None) -> List[DocumentChunk]:
        """
        Perform semantic chunking on the text with metadata extraction.
        
        Args:
            text: Full text to chunk
            metadata: Optional metadata to attach to chunks
            
        Returns:
            List of DocumentChunk objects with extracted metadata
        """
        if metadata is None:
            metadata = {}
        
        logger.info(f"Chunking text (size={self.chunk_size}, overlap={self.chunk_overlap})")
        chunks = []
        
        # Simple chunking strategy with overlap
        offset = 0
        chunk_id = 0
        
        while offset < len(text):
            end = min(offset + self.chunk_size, len(text))
            chunk_text = text[offset:end]
            
            # Extract constituency metadata from this chunk
            chunk_metadata = self._extract_constituency_metadata(chunk_text)
            
            chunk = DocumentChunk(
                content=chunk_text,
                metadata={
                    "chunk_id": chunk_id,
                    "start_pos": offset,
                    "end_pos": end,
                    **metadata,
                    **chunk_metadata,  # Add extracted metadata
                }
            )
            chunks.append(chunk)
            
            # Move offset with overlap
            offset += self.chunk_size - self.chunk_overlap
            chunk_id += 1
        
        logger.info(f"Created {len(chunks)} chunks from text with metadata enrichment")
        return chunks
    
    def embed_and_store(self, chunks: List[DocumentChunk]) -> int:
        """
        Embed chunks and store them in ChromaDB.
        
        Args:
            chunks: List of DocumentChunk objects
            
        Returns:
            Number of chunks stored
        """
        if not chunks:
            logger.warning("No chunks to embed and store")
            return 0
        
        logger.info(f"Embedding {len(chunks)} chunks")
        
        # Extract content for embedding
        texts = [chunk.content for chunk in chunks]
        ids = [str(chunk.metadata.get("chunk_id", i)) for i, chunk in enumerate(chunks)]
        
        # Generate embeddings with smaller batch size to avoid memory issues
        embeddings = self.embedding_model.encode(texts, show_progress_bar=True, batch_size=32)
        
        # Prepare documents for ChromaDB
        metadatas = [chunk.metadata for chunk in chunks]
        
        # Store in ChromaDB
        logger.info(f"Storing embeddings in ChromaDB collection: {self.collection_name}")
        self.collection.upsert(
            ids=ids,
            embeddings=embeddings.tolist(),
            metadatas=metadatas,
            documents=texts,
        )
        
        logger.info(f"Successfully stored {len(chunks)} chunks in ChromaDB")
        return len(chunks)
    
    def process_election_pdf(self, pdf_path: str) -> int:
        """
        Complete pipeline: parse PDF -> chunk -> embed -> store.
        
        Args:
            pdf_path: Path to the Election.pdf file
            
        Returns:
            Number of chunks processed
        """
        logger.info("=" * 60)
        logger.info("Starting Election PDF Processing Pipeline")
        logger.info("=" * 60)
        
        # Parse PDF
        text = self.parse_pdf(pdf_path)
        
        # Chunk text
        chunks = self.chunk_text(text, metadata={"source": "election.pdf"})
        
        # Embed and store
        num_stored = self.embed_and_store(chunks)
        
        logger.info("=" * 60)
        logger.info("PDF Processing Pipeline Completed")
        logger.info("=" * 60)
        
        return num_stored
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the current ChromaDB collection."""
        count = self.collection.count()
        return {
            "collection_name": self.collection_name,
            "num_documents": count,
            "embedding_model": EMBEDDING_MODEL,
            "chunk_size": self.chunk_size,
            "chunk_overlap": self.chunk_overlap,
        }


if __name__ == "__main__":
    # Example usage
    pdf_path = "Election.pdf"  # Place your PDF in the project root
    
    data_prep = DataPreparation()
    num_chunks = data_prep.process_election_pdf(pdf_path)
    
    stats = data_prep.get_collection_stats()
    print("\nCollection Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
