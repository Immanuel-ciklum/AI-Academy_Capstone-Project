"""
BM25 keyword search implementation for the Election RAG system.
Provides exact and partial matching for constituency/candidate names.
"""

import logging
from typing import List, Dict, Tuple
import re
from collections import defaultdict
import math

logger = logging.getLogger(__name__)


class BM25Search:
    """
    BM25 implementation for keyword-based search.
    Complements semantic search for exact matches.
    """
    
    def __init__(self, documents: List[str], k1: float = 1.5, b: float = 0.75):
        """
        Initialize BM25 with documents.
        
        Args:
            documents: List of document texts to index
            k1: BM25 parameter (saturation point for term frequency)
            b: BM25 parameter (length normalization factor)
        """
        self.k1 = k1
        self.b = b
        self.documents = documents
        self.doc_freqs = []
        self.idf = {}
        self.avgdl = 0
        
        self._build_index()
    
    def _build_index(self):
        """Build BM25 index from documents."""
        num_docs = len(self.documents)
        
        # Tokenize documents
        tokenized_docs = [self._tokenize(doc) for doc in self.documents]
        self.avgdl = sum(len(doc) for doc in tokenized_docs) / num_docs if num_docs > 0 else 0
        
        # Count document frequencies
        doc_freq = defaultdict(int)
        for doc in tokenized_docs:
            unique_tokens = set(doc)
            for token in unique_tokens:
                doc_freq[token] += 1
        
        # Calculate IDF for all tokens
        for token in doc_freq:
            self.idf[token] = math.log((num_docs - doc_freq[token] + 0.5) / (doc_freq[token] + 0.5) + 1.0)
        
        # Store document frequencies for scoring
        self.doc_freqs = tokenized_docs
        logger.info(f"Built BM25 index for {num_docs} documents with {len(self.idf)} unique tokens")
    
    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text to lowercase words."""
        text = text.lower()
        # Split on non-alphanumeric characters
        tokens = re.findall(r'\b\w+\b', text)
        return tokens
    
    def search(self, query: str, top_k: int = 5) -> List[Tuple[int, float]]:
        """
        Search for documents matching the query.
        
        Args:
            query: Search query
            top_k: Number of top results to return
            
        Returns:
            List of (document_index, score) tuples sorted by score
        """
        query_tokens = self._tokenize(query)
        scores = []
        
        for doc_idx, doc_tokens in enumerate(self.doc_freqs):
            score = 0.0
            for token in query_tokens:
                if token not in self.idf:
                    continue
                
                # Count token frequency in document
                tf = doc_tokens.count(token)
                idf = self.idf[token]
                
                # BM25 formula
                score += idf * (self.k1 + 1) * tf / (tf + self.k1 * (1 - self.b + self.b * (len(doc_tokens) / self.avgdl)))
            
            if score > 0:
                scores.append((doc_idx, score))
        
        # Sort by score (descending) and return top_k
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]


class HybridSearcher:
    """
    Combines semantic search (vector similarity) with BM25 keyword search.
    Provides better results for factual queries.
    """
    
    def __init__(self, documents: List[str], semantic_searcher=None):
        """
        Initialize hybrid searcher.
        
        Args:
            documents: List of documents for BM25 indexing
            semantic_searcher: Function that takes query and returns list of (index, score) tuples
        """
        self.bm25 = BM25Search(documents)
        self.semantic_searcher = semantic_searcher
        self.documents = documents
    
    def search(
        self,
        query: str,
        top_k: int = 5,
        semantic_weight: float = 0.6,
        keyword_weight: float = 0.4
    ) -> List[Tuple[int, float]]:
        """
        Hybrid search combining semantic and keyword matching.
        
        Args:
            query: Search query
            top_k: Number of results to return
            semantic_weight: Weight for semantic similarity (0-1)
            keyword_weight: Weight for keyword matching (0-1)
            
        Returns:
            List of (document_index, score) tuples sorted by combined score
        """
        results = {}
        
        # Get BM25 results (always available)
        bm25_results = self.bm25.search(query, top_k=top_k * 2)
        if bm25_results:
            max_bm25_score = bm25_results[0][1]
            for idx, score in bm25_results:
                normalized_score = score / max_bm25_score if max_bm25_score > 0 else 0
                results[idx] = keyword_weight * normalized_score
        
        # Get semantic results if searcher is available
        if self.semantic_searcher:
            semantic_results = self.semantic_searcher(query, top_k=top_k * 2)
            if semantic_results:
                max_semantic_score = semantic_results[0][1]
                for idx, score in semantic_results:
                    normalized_score = score / max_semantic_score if max_semantic_score > 0 else 0
                    results[idx] = results.get(idx, 0) + semantic_weight * normalized_score
        
        # Sort by combined score and return top_k
        sorted_results = sorted(results.items(), key=lambda x: x[1], reverse=True)
        return sorted_results[:top_k]
