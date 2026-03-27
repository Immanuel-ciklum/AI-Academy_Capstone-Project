"""
RAG tools for the TN Election Results - 2021 system.
Provides retrieval and search capabilities with hybrid search (semantic + keyword).
"""

import logging
from typing import List, Optional, Tuple, Dict, Any
import chromadb
import re

from langchain.tools import tool
from pydantic import BaseModel, Field

from .config import (
    CHROMA_DB_PATH,
    COLLECTION_NAME,
    NUM_RETRIEVED_CHUNKS,
    SIMILARITY_THRESHOLD,
    EMBEDDING_MODEL,
)
from .state_schema import DocumentChunk
from .bm25_search import BM25Search

logger = logging.getLogger(__name__)


class SearchInput(BaseModel):
    """Input schema for the search tool."""
    query: str = Field(description="The search query about election topics")


class CandidateSearchInput(BaseModel):
    """Input schema for candidate search tool."""
    candidate_name: str = Field(description="The name of the candidate to search for")


class PartyAnalyticsInput(BaseModel):
    """Input schema for party analytics tool."""
    party_code: str = Field(description="The party code or abbreviation (e.g., ADMK, DMK, BJD)")


class VoteCalculatorInput(BaseModel):
    """Input schema for vote calculator tool."""
    candidate_name: str = Field(description="The candidate name")
    constituency_name: str = Field(description="The constituency name")
    winner_votes: int = Field(description="Number of votes received by winner")
    runner_up_votes: int = Field(description="Number of votes received by runner-up")
    total_votes: int = Field(description="Total valid votes cast")


class RAGTools:
    """Provides RAG retrieval tools with hybrid search capabilities."""
    
    def __init__(self):
        """Initialize RAG tools with ChromaDB connection and BM25 index."""
        # Use new ChromaDB API (v1.5+)
        self.client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
        
        try:
            self.collection = self.client.get_collection(name=COLLECTION_NAME)
            logger.info(f"Connected to ChromaDB collection: {COLLECTION_NAME}")
            
            # Initialize BM25 index from existing documents
            self._init_bm25_index()
        except Exception as e:
            logger.error(f"Failed to connect to ChromaDB collection: {e}")
            self.collection = None
            self.bm25_index = None
    
    def _init_bm25_index(self):
        """Initialize BM25 index from ChromaDB documents."""
        try:
            # Fetch all documents from ChromaDB
            all_docs = self.collection.get()
            
            if all_docs and all_docs.get("documents"):
                documents = all_docs["documents"]
                self.bm25_index = BM25Search(documents)
                logger.info(f"Initialized BM25 index with {len(documents)} documents")
            else:
                logger.warning("No documents found in ChromaDB for BM25 indexing")
                self.bm25_index = None
        except Exception as e:
            logger.error(f"Error initializing BM25 index: {e}")
            self.bm25_index = None

    def _get_all_documents(self) -> Dict[str, Any]:
        """Fetch all documents, metadata, and ids from ChromaDB."""
        if not self.collection:
            return {}

        try:
            return self.collection.get(include=["documents", "metadatas"])
        except Exception as e:
            logger.error(f"Error fetching all documents: {e}")
            return {}
    
    def _detect_factual_query(self, query: str) -> bool:
        """
        Detect if query is asking for specific factual information.
        
        Args:
            query: The search query
            
        Returns:
            True if query appears to be factual (e.g., "Who won in X?" or runner-up/second place queries)
        """
        # Patterns for factual queries (flexible tense matching)
        factual_patterns = [
            r'who w(?:on|ins|ill\s+win) in',      # who won/wins/will win in
            r'who is the',
            r'what is the result',
            r'result of',
            r'candidate.*in',
            r'winner.*in',
            r'runner[\s-]?up',                    # runner-up, runner up, runnerup
            r'second[\s-]?(?:place|candidate)',   # second place, second candidate
            r'did.*win in',                       # did X win in
            r'does.*win in',                      # does X win in
            r'will.*win in',                      # will X win in
            r'in\s+[a-z]+\s+(?:constituency|district)',  # "in X constituency"
        ]
        
        query_lower = query.lower()
        for pattern in factual_patterns:
            if re.search(pattern, query_lower):
                return True
        return False
    
    def _extract_location_from_query(self, query: str) -> Optional[str]:
        """
        Extract location/constituency name from query.
        
        Args:
            query: The search query
            
        Returns:
            Extracted location name or None
        """
        # Pattern to extract location after "in", "from", etc.
        patterns = [
            r'(?:in|from)\s+([A-Za-z\s]+?)(?:\?|$)',
            r'([A-Za-z]+)\s+constituency',
            r'([A-Za-z]+)\s+district',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                location = match.group(1).strip()
                if location and len(location) > 2:
                    return location
        return None
    
    def _metadata_filter(
        self,
        results: List[Tuple[int, float]],
        query: str,
        location: Optional[str]
    ) -> List[Tuple[int, float]]:
        """
        Filter results by metadata match.
        
        Args:
            results: List of (doc_index, score) tuples
            query: Original query
            location: Extracted location from query
            
        Returns:
            Filtered and reranked results
        """
        if not location or not self.collection:
            return results
        
        # Get metadata for documents
        try:
            all_docs = self.collection.get(include=["metadatas"])
            metadatas = all_docs.get("metadatas", []) if all_docs else []
            
            location_normalized = location.lower()
            matched_results = []
            non_matched_results = []
            
            for idx, score in results:
                if idx < len(metadatas):
                    metadata = metadatas[idx]
                    constituencies = metadata.get("constituencies", "").lower()
                    candidates = metadata.get("candidates", "").lower()
                    
                    # Check if location matches constituency metadata
                    if location_normalized in constituencies or location_normalized in candidates:
                        # Boost score for metadata match
                        matched_results.append((idx, score * 1.5))
                    else:
                        non_matched_results.append((idx, score))
                else:
                    non_matched_results.append((idx, score))
            
            # Return metadata-matched results first, then others
            combined = matched_results + non_matched_results
            return combined
        
        except Exception as e:
            logger.warning(f"Error in metadata filtering: {e}")
            return results

    def _exact_location_matches(self, location: Optional[str], top_k: int) -> List[Tuple[int, float]]:
        """Return documents that explicitly contain the requested location text."""
        if not location or not self.collection:
            return []

        all_docs = self._get_all_documents()
        documents = all_docs.get("documents", []) if all_docs else []

        location_normalized = location.lower()
        exact_matches: List[Tuple[int, float]] = []
        for idx, document in enumerate(documents):
            if location_normalized in (document or "").lower():
                exact_matches.append((idx, 1.0))

        return exact_matches[:top_k]
    
    def search_election_db_semantic(self, query: str, top_k: int = None) -> List[Tuple[int, float]]:
        """
        Semantic search using vector similarity.
        
        Args:
            query: The search query
            top_k: Number of results to return
            
        Returns:
            List of (doc_index, similarity_score) tuples
        """
        if self.collection is None:
            logger.error("ChromaDB collection not initialized")
            return []
        
        if top_k is None:
            top_k = NUM_RETRIEVED_CHUNKS * 2  # Get more for hybrid combination
        
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k,
                include=["distances"]
            )
            
            semantic_results = []
            if results and results.get("distances") and results.get("ids"):
                for result_id, distance in zip(results["ids"][0], results["distances"][0]):
                    # Convert distance to similarity
                    similarity = 1 - (distance / 2.0)
                    if similarity >= SIMILARITY_THRESHOLD:
                        try:
                            semantic_results.append((int(result_id), similarity))
                        except (TypeError, ValueError):
                            logger.warning(f"Skipping non-numeric Chroma id in semantic search: {result_id}")
            
            return semantic_results
        
        except Exception as e:
            logger.error(f"Error in semantic search: {e}")
            return []
    
    def search_election_db_keyword(self, query: str, top_k: int = None) -> List[Tuple[int, float]]:
        """
        BM25 keyword search.
        
        Args:
            query: The search query
            top_k: Number of results to return
            
        Returns:
            List of (doc_index, bm25_score) tuples
        """
        if self.bm25_index is None:
            logger.warning("BM25 index not available")
            return []
        
        if top_k is None:
            top_k = NUM_RETRIEVED_CHUNKS * 2
        
        try:
            keyword_results = self.bm25_index.search(query, top_k=top_k)
            return keyword_results
        except Exception as e:
            logger.error(f"Error in keyword search: {e}")
            return []
    
    def search_election_db_hybrid(
        self,
        query: str,
        top_k: int = None,
        semantic_weight: float = 0.45,
        keyword_weight: float = 0.35
    ) -> List[Tuple[int, float]]:
        """
        Hybrid search combining semantic and keyword matching.
        
        Args:
            query: The search query
            top_k: Number of results to return
            semantic_weight: Weight for semantic similarity
            keyword_weight: Weight for keyword matching
            
        Returns:
            List of (doc_index, combined_score) tuples
        """
        if top_k is None:
            top_k = NUM_RETRIEVED_CHUNKS
        
        # Get semantic results
        semantic_results = self.search_election_db_semantic(query, top_k=top_k * 2)
        
        # Get keyword results
        keyword_results = self.search_election_db_keyword(query, top_k=top_k * 2)

        # Get exact location matches for constituency-style queries
        location = self._extract_location_from_query(query)
        exact_location_results = self._exact_location_matches(location, top_k=top_k * 4)
        
        # Combine scores
        combined_scores: Dict[int, float] = {}
        
        if semantic_results:
            max_semantic = max(score for _, score in semantic_results)
            for idx, score in semantic_results:
                normalized = score / max_semantic if max_semantic > 0 else 0
                combined_scores[idx] = semantic_weight * normalized
        
        if keyword_results:
            max_keyword = max(score for _, score in keyword_results)
            for idx, score in keyword_results:
                normalized = score / max_keyword if max_keyword > 0 else 0
                combined_scores[idx] = combined_scores.get(idx, 0) + keyword_weight * normalized

        if exact_location_results:
            for idx, score in exact_location_results:
                combined_scores[idx] = combined_scores.get(idx, 0) + 1.2 * score
        
        # Sort by combined score
        hybrid_results = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Apply metadata filtering for location-based queries
        filtered_results = self._metadata_filter(hybrid_results, query, location)
        
        return filtered_results[:top_k]
    
    def search_election_db(self, query: str, top_k: int = None) -> List[DocumentChunk]:
        """
        Search the election knowledge base using hybrid approach.
        
        Uses semantic search by default, but switches to hybrid search for factual queries.
        
        Args:
            query: The search query
            top_k: Number of results to return (uses config default if None)
            
        Returns:
            List of relevant DocumentChunk objects with scores
        """
        if self.collection is None:
            logger.error("ChromaDB collection not initialized")
            return []
        
        if top_k is None:
            top_k = NUM_RETRIEVED_CHUNKS
        
        logger.info(f"Searching for: {query}")
        
        try:
            # Determine search strategy
            is_factual = self._detect_factual_query(query)
            
            if is_factual:
                logger.info("Detected factual query - using hybrid search")
                results = self.search_election_db_hybrid(query, top_k=top_k)
            else:
                logger.info("Using semantic search")
                results = self.search_election_db_semantic(query, top_k=top_k)
            
            # Convert indices to DocumentChunk objects
            chunks = []
            if results:
                all_docs = self._get_all_documents()
                
                documents = all_docs.get("documents", [])
                metadatas = all_docs.get("metadatas", [])
                
                for idx, score in results:
                    if idx < len(documents) and idx < len(metadatas):
                        chunk = DocumentChunk(
                            content=documents[idx],
                            metadata=metadatas[idx],
                            score=score
                        )
                        chunks.append(chunk)
            
            logger.info(f"Retrieved {len(chunks)} relevant chunks (factual={is_factual})")
            return chunks
        
        except Exception as e:
            logger.error(f"Error querying ChromaDB: {e}")
            return []
    
    def candidate_search(self, candidate_name: str) -> Dict[str, Any]:
        """
        Search for all constituencies where a candidate contested.
        
        Args:
            candidate_name: Name of the candidate to search for
            
        Returns:
            Dictionary with candidate info and constituencies
        """
        try:
            all_docs = self._get_all_documents()
            documents = all_docs.get("documents", [])
            metadatas = all_docs.get("metadatas", [])
            
            candidate_lower = candidate_name.lower()
            constituencies = set()
            matches = []
            
            # Search through all documents for candidate mention
            for idx, document in enumerate(documents):
                if candidate_lower in (document or "").lower():
                    match_text = document[:200] + "..." if len(document) > 200 else document
                    matches.append(match_text)
                    
                    # Extract constituency from metadata if available
                    if idx < len(metadatas):
                        metadata = metadatas[idx]
                        constituency = metadata.get("constituencies", "")
                        if constituency:
                            constituencies.add(constituency)
            
            result = {
                "candidate": candidate_name,
                "found_count": len(matches),
                "constituencies": list(constituencies),
                "matches": matches[:5],  # Return top 5 matches
                "status": "found" if matches else "not_found"
            }
            
            logger.info(f"Candidate search for '{candidate_name}': found in {len(matches)} chunks, {len(constituencies)} constituencies")
            return result
            
        except Exception as e:
            logger.error(f"Error in candidate search: {e}")
            return {"candidate": candidate_name, "status": "error", "error": str(e)}
    
    def party_analytics(self, party_code: str) -> Dict[str, Any]:
        """
        Calculate party-wide statistics from election results.
        
        Args:
            party_code: Party code (e.g., ADMK, DMK, BJD)
            
        Returns:
            Dictionary with party statistics
        """
        try:
            all_docs = self._get_all_documents()
            documents = all_docs.get("documents", [])
            metadatas = all_docs.get("metadatas", [])
            
            party_lower = party_code.lower()
            constituencies_won = []
            total_appearances = 0
            total_votes = 0
            
            # Search through documents for party mentions
            for idx, document in enumerate(documents):
                doc_lower = (document or "").lower()
                
                if party_lower in doc_lower:
                    total_appearances += 1
                    
                    # Extract constituency if available
                    if idx < len(metadatas):
                        metadata = metadatas[idx]
                        constituency = metadata.get("constituencies", "")
                        if constituency:
                            constituencies_won.append(constituency)
                    
                    # Try to extract vote count from document (simple regex)
                    vote_pattern = r'(\d+(?:,\d+)*)\s*votes?'
                    vote_matches = re.findall(vote_pattern, doc_lower)
                    if vote_matches:
                        try:
                            votes = int(vote_matches[0].replace(",", ""))
                            total_votes += votes
                        except (ValueError, IndexError):
                            pass
            
            unique_constituencies = list(set(constituencies_won))
            
            result = {
                "party": party_code,
                "constituencies_won": unique_constituencies,
                "total_constituencies": len(unique_constituencies),
                "appearances_in_documents": total_appearances,
                "total_votes_found": total_votes,
                "status": "found" if total_appearances > 0 else "not_found"
            }
            
            logger.info(f"Party analytics for '{party_code}': {len(unique_constituencies)} constituencies, {total_appearances} appearances")
            return result
            
        except Exception as e:
            logger.error(f"Error in party analytics: {e}")
            return {"party": party_code, "status": "error", "error": str(e)}
    
    def vote_calculator(
        self,
        candidate_name: str,
        constituency_name: str,
        winner_votes: int,
        runner_up_votes: int,
        total_votes: int
    ) -> Dict[str, Any]:
        """
        Calculate vote percentages and margins.
        
        Args:
            candidate_name: Name of the candidate
            constituency_name: Name of the constituency
            winner_votes: Votes received by winner
            runner_up_votes: Votes received by runner-up
            total_votes: Total valid votes cast
            
        Returns:
            Dictionary with calculated metrics
        """
        try:
            # Validate inputs
            if total_votes <= 0:
                return {
                    "status": "error",
                    "error": "Total votes must be greater than 0"
                }
            
            # Calculate percentages
            winner_percentage = (winner_votes / total_votes) * 100
            runner_up_percentage = (runner_up_votes / total_votes) * 100
            
            # Calculate margin
            vote_margin = winner_votes - runner_up_votes
            margin_percentage = (vote_margin / total_votes) * 100
            
            # Calculate invalid votes
            valid_votes_in_data = winner_votes + runner_up_votes
            other_votes = total_votes - valid_votes_in_data
            
            result = {
                "candidate": candidate_name,
                "constituency": constituency_name,
                "winner_votes": winner_votes,
                "winner_percentage": round(winner_percentage, 2),
                "runner_up_votes": runner_up_votes,
                "runner_up_percentage": round(runner_up_percentage, 2),
                "vote_margin": vote_margin,
                "margin_percentage": round(margin_percentage, 2),
                "total_votes": total_votes,
                "other_votes": other_votes,
                "status": "success"
            }
            
            logger.info(f"Vote calculation for {candidate_name} in {constituency_name}: {winner_percentage:.2f}% win margin {vote_margin}")
            return result
            
        except Exception as e:
            logger.error(f"Error in vote calculator: {e}")
            return {"status": "error", "error": str(e)}
    
    def format_retrieved_context(self, chunks: List[DocumentChunk]) -> str:
        """
        Format retrieved chunks into readable context for the LLM.
        
        Args:
            chunks: List of DocumentChunk objects
            
        Returns:
            Formatted context string
        """
        if not chunks:
            return "No relevant context found in the knowledge base."
        
        formatted = "Retrieved Context:\n" + "=" * 60 + "\n"
        
        for i, chunk in enumerate(chunks, 1):
            formatted += f"\n[Chunk {i}] (Relevance: {chunk.score:.2%})\n"
            
            # Include metadata if available
            if chunk.metadata and "constituencies" in chunk.metadata:
                formatted += f"[Constituencies: {chunk.metadata['constituencies']}]\n"
            
            formatted += f"{chunk.content}\n"
            formatted += "-" * 60 + "\n"
        
        return formatted


# Create a singleton instance for use across the application
_rag_tools_instance = None


def get_rag_tools() -> RAGTools:
    """Get or create the RAG tools singleton instance."""
    global _rag_tools_instance
    if _rag_tools_instance is None:
        _rag_tools_instance = RAGTools()
    return _rag_tools_instance


# LangChain Tool definition for use in the agent
@tool("search_election_knowledge_base")
def search_election_db_tool(query: str) -> str:
    """
    Search the election knowledge base for relevant information.
    
    This tool queries the ChromaDB vector store for chunks related to the user's question,
    performing semantic search on the embedded election document.
    
    Args:
        query: The question or topic to search for
        
    Returns:
        Formatted context from the knowledge base
    """
    rag_tools = get_rag_tools()
    chunks = rag_tools.search_election_db(query)
    return rag_tools.format_retrieved_context(chunks)


@tool("candidate_search")
def candidate_search_tool(candidate_name: str) -> str:
    """
    Find all constituencies where a specific candidate contested.
    
    This tool searches the knowledge base for mentions of a candidate's name
    and identifies all constituencies where they appeared in election results.
    
    Args:
        candidate_name: The name of the candidate to search for
        
    Returns:
        JSON string with candidate search results including constituencies
    """
    rag_tools = get_rag_tools()
    result = rag_tools.candidate_search(candidate_name)
    
    # Format as readable output
    if result["status"] == "found":
        output = f"Candidate: {result['candidate']}\n"
        output += f"Found in {result['found_count']} document chunks\n"
        output += f"Constituencies: {', '.join(result['constituencies'])}\n"
        output += f"Sample matches:\n"
        for match in result['matches']:
            output += f"  - {match}\n"
        return output
    else:
        return f"Candidate '{candidate_name}' not found in the knowledge base."


@tool("party_analytics")
def party_analytics_tool(party_code: str) -> str:
    """
    Get party-wide statistics and performance metrics.
    
    This tool analyzes the knowledge base to compute aggregate statistics
    for a political party, including constituencies won and total votes.
    
    Args:
        party_code: Party code or abbreviation (e.g., ADMK, DMK, BJD)
        
    Returns:
        JSON string with party analytics including wins and performance
    """
    rag_tools = get_rag_tools()
    result = rag_tools.party_analytics(party_code)
    
    # Format as readable output
    if result["status"] == "found":
        output = f"Party: {result['party']}\n"
        output += f"Constituencies Won: {result['total_constituencies']}\n"
        if result['constituencies_won']:
            output += f"Constituencies List: {', '.join(result['constituencies_won'])}\n"
        output += f"Appearances in Documents: {result['appearances_in_documents']}\n"
        output += f"Total Votes Found: {int(float(result['total_votes_found'])):,}\n"
        return output
    else:
        return f"No results found for party '{party_code}'."


@tool("vote_calculator")
def vote_calculator_tool(
    candidate_name: str,
    constituency_name: str,
    winner_votes: int,
    runner_up_votes: int,
    total_votes: int
) -> str:
    """
    Calculate vote percentages and winning margins.
    
    This tool performs arithmetic on election vote counts to calculate
    winning percentages, runner-up percentages, and margin of victory.
    
    Args:
        candidate_name: Name of the winning candidate
        constituency_name: Name of the constituency
        winner_votes: Number of votes received by winner
        runner_up_votes: Number of votes received by runner-up
        total_votes: Total valid votes cast
        
    Returns:
        Formatted string with vote calculations and percentages
    """
    rag_tools = get_rag_tools()
    result = rag_tools.vote_calculator(
        candidate_name,
        constituency_name,
        winner_votes,
        runner_up_votes,
        total_votes
    )
    
    # Format as readable output
    if result["status"] == "success":
        output = f"Vote Analysis: {result['candidate']} in {result['constituency']}\n"
        output += f"Winner Votes: {int(float(result['winner_votes'])):,} ({result['winner_percentage']:.2f}%)\n"
        output += f"Runner-up Votes: {int(float(result['runner_up_votes'])):,} ({result['runner_up_percentage']:.2f}%)\n"
        output += f"Winning Margin: {int(float(result['vote_margin'])):,} votes ({result['margin_percentage']:.2f}%)\n"
        output += f"Total Valid Votes: {int(float(result['total_votes'])):,}\n"
        if result['other_votes'] > 0:
            output += f"Other Candidates: {int(float(result['other_votes'])):,} votes\n"
        return output
    else:
        return f"Error in vote calculation: {result.get('error', 'Unknown error')}"


# Export tools for the agent
AVAILABLE_TOOLS = [
    search_election_db_tool,
    candidate_search_tool,
    party_analytics_tool,
    vote_calculator_tool
]
