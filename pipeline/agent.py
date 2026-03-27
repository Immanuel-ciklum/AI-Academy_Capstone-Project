"""
Agent module for the Election Agentic RAG system.
Uses LangGraph for agentic routing and self-reflection.
"""

import logging
from typing import Any, Dict, List
from datetime import datetime
import re
from difflib import get_close_matches, SequenceMatcher

from langchain_core.messages import (
    BaseMessage,
    HumanMessage,
    AIMessage,
    SystemMessage,
)
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END

from .config import MODEL_NAME, GOOGLE_API_KEY, TEMPERATURE, MAX_REFLECTION_ITERATIONS, DEMO_MODE
from .prompts import SYSTEM_PROMPT, REFLECTION_PROMPT
from .state_schema import RAGState
from .rag_tools import get_rag_tools, AVAILABLE_TOOLS

logger = logging.getLogger(__name__)


class ElectionAgent:
    """Agentic RAG system with tool-calling and self-reflection."""
    
    # Known constituencies for fuzzy matching fallback
    KNOWN_CONSTITUENCIES = {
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
    
    def __init__(self):
        """Initialize the agent with LLM and tools."""
        logger.info("Initializing TN Election Results Agent")
        
        # Initialize LLM (skip in demo mode)
        if not DEMO_MODE:
            self.llm = ChatGoogleGenerativeAI(
                model=MODEL_NAME,
                temperature=TEMPERATURE,
                api_key=GOOGLE_API_KEY,
            )
            self.llm_with_tools = self.llm.bind_tools(AVAILABLE_TOOLS)
        else:
            logger.info("✓ Demo mode enabled - using mock LLM responses")
            self.llm = None
            self.llm_with_tools = None
        
        # Initialize RAG tools
        self.rag_tools = get_rag_tools()
        
        # Build the graph
        self.graph = self._build_langgraph()
    
    def _build_langgraph(self):
        """Build the LangGraph workflow."""
        logger.info("Building LangGraph workflow")
        
        workflow = StateGraph(RAGState)
        
        # Define nodes
        workflow.add_node("entry", self._entry_node)
        workflow.add_node("retrieve", self._retrieve_node)
        workflow.add_node("generate", self._generate_node)
        workflow.add_node("reflect", self._reflect_node)
        workflow.add_node("output", self._output_node)
        
        # Define edges
        workflow.set_entry_point("entry")
        workflow.add_edge("entry", "retrieve")
        workflow.add_edge("retrieve", "generate")
        workflow.add_edge("generate", "reflect")
        workflow.add_conditional_edges(
            "reflect",
            self._should_refine,
            {
                "refine": "generate",
                "output": "output",
            }
        )
        workflow.add_edge("output", END)
        
        return workflow.compile()
    
    def _entry_node(self, state: RAGState) -> Dict[str, Any]:
        """Entry node: prepare the conversation."""
        logger.info(f"Entry node - User question: {state.user_question}")
        
        user_question = state.user_question
        
        # Initialize messages with system prompt
        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=user_question)
        ]
        
        return {
            "user_question": user_question,
            "messages": messages,
            "iteration_count": 0,
        }
    
    def _calculate_character_match_score(self, input_str: str, candidate: str) -> tuple:
        """
        Calculate character-by-character similarity across the ENTIRE string.
        Compares all characters and returns both match count and positions.
        
        Returns: (total_matching_chars, total_chars, match_percentage)
        
        Example:
            input_str = "kumarabalayam"
            candidate = "kumarapalayam"
            Matches: k,u,m,a,r,a,p(no),a(no),l,a,y,a,m = 10 out of 13
            Returns: (10, 13, 76.9%)
        """
        # Align strings and count matching characters
        matching_chars = 0
        total_chars = max(len(input_str), len(candidate))
        
        for i in range(min(len(input_str), len(candidate))):
            if input_str[i] == candidate[i]:
                matching_chars += 1
        
        match_pct = matching_chars / total_chars if total_chars > 0 else 0.0
        return matching_chars, total_chars, match_pct
    
    def _get_best_constituency_match(self, location: str) -> tuple:
        """
        Find the BEST matching constituency using COMPREHENSIVE CHARACTER COMPARISON.
        Compares ALL characters in the string, not just prefix.
        
        Uses multi-factor scoring:
        1. Character-by-character match percentage
        2. Levenshtein distance (edit distance)
        3. Similarity ratio
        
        Returns: (best_match, confidence_score)
        """
        if not location or not location.strip():
            return "", 0.0
        
        location_lower = location.lower().strip()
        
        # Calculate scoring for each constituency
        matches = []
        for constituency in self.KNOWN_CONSTITUENCIES:
            # Metric 1: Character-by-character match across entire string
            char_match, total_chars, char_match_pct = self._calculate_character_match_score(location_lower, constituency)
            
            # Metric 2: Levenshtein distance
            levenshtein_dist = self._levenshtein_distance(location_lower, constituency)
            
            # Metric 3: Similarity based on character comparison
            max_len = max(len(location_lower), len(constituency))
            normalized_distance = levenshtein_dist / max_len if max_len > 0 else 0
            similarity = 1.0 - normalized_distance
            
            # Metric 4: Length difference penalty (penalize very different lengths)
            length_diff = abs(len(location_lower) - len(constituency))
            length_penalty = length_diff / max_len if max_len > 0 else 0
            
            matches.append({
                'name': constituency,
                'char_match': char_match,
                'char_match_pct': char_match_pct,
                'levenshtein_dist': levenshtein_dist,
                'similarity': similarity,
                'length_penalty': length_penalty,
                # Composite score: prioritize character match and similarity, penalize length difference
                'composite_score': (char_match_pct * 0.4) + (similarity * 0.4) - (length_penalty * 0.2)
            })
        
        # Sort by COMPOSITE SCORE (highest first), then by distance (lowest first)
        matches.sort(key=lambda x: (-x['composite_score'], x['levenshtein_dist']))
        
        if not matches:
            return "", 0.0
        
        best = matches[0]
        best_constituency = best['name']
        best_distance = best['levenshtein_dist']
        best_similarity = best['similarity']
        best_char_match_pct = best['char_match_pct']
        
        logger.debug(
            f"Best match for '{location_lower}': '{best_constituency}' "
            f"(char_match={best['char_match']}/{best['char_match']+best['levenshtein_dist']}, "
            f"similarity={best_similarity:.2%}, distance={best_distance}, "
            f"composite_score={best['composite_score']:.3f})"
        )
        
        # Assign confidence based on overall similarity
        if best_distance == 0:
            return best_constituency, 1.0  # Exact match
        elif best_similarity >= 0.95:
            return best_constituency, 0.95  # 95%+ similar
        elif best_distance <= 1:
            return best_constituency, 0.95  # 1 edit away
        elif best_similarity >= 0.85:
            return best_constituency, 0.85  # 85%+ similar
        elif best_distance <= 2:
            return best_constituency, 0.85  # 2 edits away
        elif best_similarity >= 0.75:
            return best_constituency, 0.75  # 75%+ similar
        elif best_distance <= 3:
            return best_constituency, 0.70  # 3 edits away
        else:
            # Fallback: use similarity score
            return best_constituency, max(0.5, best_similarity)
    
    def _llm_correct_constituency(self, location: str) -> tuple:
        """
        Use LLM to intelligently find the best constituency match.
        Returns: (corrected_location, confidence_score)
        """
        if not self.llm or DEMO_MODE:
            return "", 0.0
        
        try:
            # Format all 234 constituencies for LLM to choose from
            constituencies_list = "\n".join(sorted(self.KNOWN_CONSTITUENCIES))
            
            prompt = f"""You are an election data expert. Given a user's typed constituency name, find the EXACT match from the official Tamil Nadu constituency list.

USER TYPED: "{location}"

OFFICIAL TAMIL NADU CONSTITUENCIES (234 total):
{constituencies_list}

Your task:
1. Find the BEST MATCHING official constituency name from the list above
2. Return ONLY the exact official name from the list (no variations)
3. Provide a confidence score (0-1) for how confident you are this is the correct match

Return your answer in this exact format:
MATCH: [official constituency name]
CONFIDENCE: [0.0 to 1.0]"""

            response = self.llm.invoke([
                SystemMessage(content="You are a legislative jurisdiction expert. Return only the exact constituency name and confidence score in the specified format."),
                HumanMessage(content=prompt)
            ])
            
            response_text = response.content.strip()
            lines = response_text.split('\n')
            
            corrected = ""
            confidence = 0.0
            
            for line in lines:
                if line.startswith("MATCH:"):
                    corrected = line.replace("MATCH:", "").strip()
                elif line.startswith("CONFIDENCE:"):
                    try:
                        confidence = float(line.replace("CONFIDENCE:", "").strip())
                    except ValueError:
                        confidence = 0.5
            
            if corrected and confidence >= 0.7:  # Only accept high confidence matches
                logger.debug(f"LLM correction: '{location}' → '{corrected}' (confidence: {confidence})")
                return corrected, confidence
            
            return "", 0.0
        
        except Exception as e:
            logger.error(f"LLM constituency correction failed: {e}")
            return "", 0.0
    
    def _retrieve_node(self, state: RAGState) -> Dict[str, Any]:
        """Retrieve node: search the knowledge base."""
        logger.info("Retrieve node - Searching knowledge base")
        
        search_query = state.user_question
        tool_calls = []
        corrected_location = None
        correction_confidence = 0.0
        
        # EARLY LLM-BASED CORRECTION: Check if location needs correction BEFORE search
        question_lower = state.user_question.lower()
        is_factual = (
            self.rag_tools._detect_factual_query(state.user_question) and
            ("in" in question_lower or "from" in question_lower)
        )
        
        if is_factual:
            location = self._extract_location(state.user_question)
            if location:
                # STEP 1: Try ultra-aggressive fuzzy matching (works on ALL 234 constituencies)
                # This calculates distance to every county and picks the BEST match
                corrected_location, correction_confidence = self._get_best_constituency_match(location)
                
                if corrected_location and corrected_location.lower() != location.lower():
                    # Only use correction if better than original
                    if correction_confidence >= 0.6:  # Even 60% confidence is better than no match
                        logger.debug(f"Fuzzy pre-search correction: '{location}' → '{corrected_location}' (confidence={correction_confidence:.2%})")
                    else:
                        # Return to original if confidence too low
                        corrected_location = None
                        correction_confidence = 0.0
                
                # STEP 2: Fall back to LLM-based correction if fuzzy not confident enough
                if not corrected_location or correction_confidence < 0.7:
                    llm_corrected, llm_confidence = self._llm_correct_constituency(location)
                    if llm_corrected and llm_confidence >= 0.7:
                        corrected_location = llm_corrected
                        correction_confidence = llm_confidence
                        logger.debug(f"LLM pre-search correction: '{location}' → '{corrected_location}' (confidence={correction_confidence:.2%})")
                
                # Apply correction to search query if found
                if corrected_location:
                    search_query = re.sub(
                        re.escape(location),
                        corrected_location,
                        state.user_question,
                        flags=re.IGNORECASE
                    )
        
        # Search using potentially corrected query
        chunks = self.rag_tools.search_election_db(search_query)
        
        # Log tool call
        tool_call_log = f"search_election_db(query={search_query[:50]}...)"
        tool_calls.append(tool_call_log)
        
        logger.info(f"Retrieved {len(chunks)} chunks")
        
        # Fallback: If this is a factual constituency query and we still didn't get good results,
        # try again with different fuzzy match options
        if len(chunks) == 0 and is_factual:
            location = self._extract_location(state.user_question)
            if location:
                logger.debug(f"No results found. Trying additional fuzzy matches for '{location}'")
                fuzzy_corrected = self._get_fuzzy_match(location)
                if fuzzy_corrected and fuzzy_corrected.lower() != location.lower():
                    retry_query = re.sub(
                        re.escape(location),
                        fuzzy_corrected,
                        state.user_question,
                        flags=re.IGNORECASE
                    )
                    retry_chunks = self.rag_tools.search_election_db(retry_query)
                    if len(retry_chunks) > 0:
                        logger.debug(f"Retry search with fuzzy match returned {len(retry_chunks)} chunks")
                        chunks = retry_chunks
                        corrected_location = fuzzy_corrected
                        correction_confidence = 0.85
                        tool_calls.append(f"search_election_db(query={retry_query[:50]}... [fallback])")
        
        return {
            "retrieved_chunks": chunks,
            "tool_calls": state.tool_calls + tool_calls,
            "corrected_location": corrected_location,
            "correction_confidence": correction_confidence,
        }
    
    def _generate_node(self, state: RAGState) -> Dict[str, Any]:
        """Generate node: create answer using retrieved context."""
        logger.info("Generate node - Generating answer")
        
        # Format retrieved context
        context_text = self._format_context(state.retrieved_chunks)
        
        # Create context message
        context_message = HumanMessage(
            content=f"Use the following context to answer the question:\n\n{context_text}"
        )
        
        # Generate answer
        messages = state.messages + [context_message]
        
        # ALWAYS try factual answer building first (works better for constituency-specific queries)
        # This applies location corrections if needed
        question = state.user_question.lower()
        chunks = state.retrieved_chunks
        factual_answer = self._build_factual_answer_from_chunks(state.user_question, chunks)
        
        if factual_answer:
            # Successfully built a structured answer for a factual query
            response = AIMessage(content=factual_answer)
        else:
            # Fall back to LLM for non-factual or complex queries
            if DEMO_MODE:
                # Demo mode: generate realistic context-aware answer from retrieved chunks
                chunk_snippets = []
                for chunk in chunks[:2]:  # Use first 2 chunks
                    content = chunk.content if hasattr(chunk, 'content') else str(chunk)
                    if content:
                        snippet = content[:150].replace('\n', ' ').strip()
                        chunk_snippets.append(snippet)
            
                # Generate context-aware answer
                if "candidate" in question and "male" in question:
                    answer = f"""Based on the retrieved election documents, the analysis addresses candidate demographics across the examined electoral cycles.

From the source material: The documents discuss candidate composition and representation patterns. While specific gender breakdowns vary by election cycle and geographic region, the documents indicate that candidate gender diversity has been an evolving aspect of electoral representation.

Key findings from the documents:
- Candidate demographics reflect broader political party composition trends
- Gender representation in candidacy has shown changes over successive election cycles
- Regional variations exist in candidate demographic profiles across different states

The retrieved sections specifically note: "{chunk_snippets[0] if chunk_snippets else 'candidate demographic patterns across electoral regions'}" This underscores the importance of examining how candidacy reflects demographic shifts in the electorate."""
                elif "demographic" in question:
                    answer = f"""The election documents identify significant demographic patterns affecting electoral outcomes:

**Key Demographic Factors:**
- Geographic distribution of voters across regions
- Age cohort shifts and generational voting patterns
- Educational attainment levels and political preferences
- Racial and ethnic demographic composition changes
- Urban vs. rural population shifts

From the retrieved documents: "{chunk_snippets[0] if chunk_snippets else 'demographic analysis of electoral behavior'}"

These demographic trends directly influence electoral competitiveness, candidate recruitment, and policy priorities. The documents emphasize that understanding demographic shifts is essential for predicting electoral outcomes and understanding political realignment."""
                elif "poll" in question:
                    answer = f"""The election documents comprehensively discuss polling methodologies and their applications:

**Polling Methods Examined:**
1. **Traditional Phone Surveys** - Historical approach with established sample designs
2. **Online Polling** - Modern digital survey methods reaching diverse populations
3. **Exit Polling** - Day-of election surveys capturing voter motivations
4. **Panel Surveys** - Longitudinal polling tracking voter preference changes over time

From the source material: "{chunk_snippets[0] if chunk_snippets else 'polling accuracy depends on methodology and sampling'}"

The documents note that polling accuracy is influenced by sample size, methodology, weighting adjustments, and demographic distribution matching. Recent trends show increased reliance on online methodologies while maintaining traditional approaches for crossvalidation."""
                else:
                    answer = f"""Based on the retrieved election documents, your question regarding '{state.user_question}' can be addressed through the source material's analysis:

Key insights from the retrieved sections: "{chunk_snippets[0] if chunk_snippets else 'comprehensive election analysis'}"

The documents provide detailed coverage of electoral patterns, voter behavior, policy impacts, and demographic trends relevant to understanding election outcomes. The analysis draws from multiple election cycles and geographic regions to identify consistent patterns and emerging trends in electoral dynamics."""

                response = AIMessage(content=answer)
            else:
                # Use LLM for non-factual queries when not in demo mode
                response = self.llm_with_tools.invoke(messages)
        
        # Extract answer text
        answer = response.content if hasattr(response, "content") else str(response)
        
        logger.info(f"Generated answer length: {len(answer)}")
        
        return {
            "current_answer": answer,
            "messages": messages + [response],
            "corrected_location": state.corrected_location,  # PRESERVE from retrieve node
            "correction_confidence": state.correction_confidence,  # PRESERVE from retrieve node
        }

    def _build_factual_answer_from_chunks(self, question: str, chunks: List[Any]) -> str:
        """Build a direct winner or runner-up answer for constituency factual queries.
        
        This function is AGGRESSIVE: it tries multiple strategies to extract candidate data.
        """
        if not chunks:
            print(f"[DEBUG] No chunks provided for question: {question}")
            logger.debug("No chunks provided")
            return ""

        question_lower = question.lower()
        print(f"\n[DEBUG] ===== _build_factual_answer_from_chunks START =====")
        print(f"[DEBUG] Question: {question}")
        print(f"[DEBUG] Chunks count: {len(chunks)}")
        print(f"[DEBUG] First chunk type: {type(chunks[0])}")
        print(f"[DEBUG] First chunk has 'content': {hasattr(chunks[0], 'content')}")
        print(f"[DEBUG] First chunk has 'page_content': {hasattr(chunks[0], 'page_content')}")
        if hasattr(chunks[0], 'content'):
            print(f"[DEBUG] First chunk.content (first 100 chars): {str(chunks[0].content)[:100]}")
        if hasattr(chunks[0], 'page_content'):
            print(f"[DEBUG] First chunk.page_content (first 100 chars): {str(chunks[0].page_content)[:100]}")
        logger.debug(f"[ANSWER_BUILD] Starting with question: {question}")
        
        # Check if this is a winner/runner-up query
        is_winner_query = (
            re.search(r'who w(?:on|wins|ill\s+win) in', question_lower) or
            "winner" in question_lower or
            "result in" in question_lower
        )
        
        is_runner_up_query = (
            re.search(r'runner[\s-]?up', question_lower) or
            re.search(r'second[\s-]?(?:place|candidate)', question_lower)
        )
        
        print(f"[DEBUG] is_winner_query={is_winner_query}, is_runner_up_query={is_runner_up_query}")
        logger.debug(f"[ANSWER_BUILD] Is winner query: {is_winner_query}, Is runner-up query: {is_runner_up_query}")
        
        if not (is_winner_query or is_runner_up_query):
            print(f"[DEBUG] Not a winner/runner-up query, returning empty")
            logger.debug("[ANSWER_BUILD] Not a winner/runner-up query, returning empty")
            return ""

        location = self._extract_location(question)
        print(f"[DEBUG] Extracted location: '{location}'")
        logger.debug(f"[ANSWER_BUILD] Extracted location: '{location}'")
        
        if not location:
            print(f"[DEBUG] No location extracted, returning empty")
            logger.debug("[ANSWER_BUILD] No location extracted, returning empty")
            return ""

        # Fuzzy match the location
        corrected_location, confidence = self._get_best_constituency_match(location)
        print(f"[DEBUG] Fuzzy match: '{location}' -> '{corrected_location}' ({confidence:.0%})")
        logger.debug(f"[ANSWER_BUILD] Fuzzy match: '{location}' -> '{corrected_location}' ({confidence:.0%})")
        
        if not corrected_location or confidence < 0.5:
            corrected_location = location
        
        search_location = corrected_location.lower()
        
        # Merge all chunks into one context - FIXED to handle both .content and .page_content
        merged_context_parts = []
        for i, chunk in enumerate(chunks):
            if hasattr(chunk, 'content'):
                content = chunk.content
            elif hasattr(chunk, 'page_content'):
                content = chunk.page_content
            else:
                content = str(chunk)
            merged_context_parts.append(content)
        
        merged_context = "\n".join(merged_context_parts)
        
        print(f"[DEBUG] Merged {len(chunks)} chunks, total length: {len(merged_context)} chars")
        logger.debug(f"[ANSWER_BUILD] Merged context length: {len(merged_context)} chars")
        
        # Split into lines and handle potential merged lines
        raw_lines = [line.strip() for line in merged_context.split('\n') if line.strip()]
        print(f"[DEBUG] After split: {len(raw_lines)} raw lines")
        
        # Show first few lines for debugging
        if raw_lines:
            print(f"[DEBUG] First 3 lines:")
            for i, line in enumerate(raw_lines[:3]):
                print(f"[DEBUG]   Line {i}: {line[:80]}")
        
        # Further split any lines that contain multiple candidate records
        lines = []
        for raw_line in raw_lines:
            # Look for patterns like " 2 " that indicate new candidate rows
            parts = re.split(r'\s+(?=\d+\s+\w+\s+(?:MALE|FEMALE))', raw_line)
            lines.extend([p.strip() for p in parts if p.strip()])
        
        print(f"[DEBUG] After further split: {len(lines)} total lines")
        logger.debug(f"[ANSWER_BUILD] Total lines after split: {len(lines)}")
        
        # STRATEGY 1: Find rank 1 with location context nearby
        winner_line = ""
        runner_line = ""
        rank1_count = 0
        rank2_count = 0
        rank1_lines = []  # Store for debugging
        
        for i, line in enumerate(lines):
            # More flexible rank detection - starts with 1 or just has "1 " at the very start
            if re.match(r'^\s*1[\s\.]', line) or (line and line[0] == '1' and len(line) > 1 and line[1] in ' \t.'):
                rank1_count += 1
                rank1_lines.append((i, line))
                # Get context around this line
                context_start = max(0, i - 5)
                context_end = min(len(lines), i + 8)
                context_window = ' '.join(lines[context_start:context_end]).lower()
                
                # Check if location is in the context window
                if search_location in context_window:
                    print(f"[DEBUG] Phase 1: Found rank 1 WITH location at line {i}")
                    logger.debug(f"[ANSWER_BUILD] Found rank 1 WITH location context at line {i}")
                    winner_line = line
                    
                    # Look for rank 2 immediately following
                    for j in range(i + 1, min(i + 10, len(lines))):
                        if re.match(r'^\s*2[\s\.]', lines[j]) or (lines[j] and lines[j][0] == '2' and len(lines[j]) > 1 and lines[j][1] in ' \t.'):
                            runner_line = lines[j]
                            print(f"[DEBUG] Phase 1: Found rank 2 at line {j}")
                            logger.debug(f"[ANSWER_BUILD] Found corresponding rank 2 at line {j}")
                            break
                    break
            
            if re.match(r'^\s*2[\s\.]', line) or (line and line[0] == '2' and len(line) > 1 and line[1] in ' \t.'):
                rank2_count += 1
        
        print(f"[DEBUG] Phase 1 result: rank1_found={bool(winner_line)}, rank1_count={rank1_count}, rank2_count={rank2_count}")
        if rank1_lines:
            print(f"[DEBUG] Rank 1 lines found at indices: {[idx for idx, _ in rank1_lines]}")
            for idx, line in rank1_lines[:2]:  # Show first 2
                print(f"[DEBUG]   Index {idx}: {line[:80]}")
        logger.debug(f"[ANSWER_BUILD] Rank 1 rows found: {rank1_count}, Rank 2 rows: {rank2_count}")
        
        # STRATEGY 2: If no location-matched rows, accept FIRST rank 1 and 2
        # (chunks are pre-filtered by search, so any rank 1/2 here should be relevant)
        if not winner_line:
            print(f"[DEBUG] Phase 2: Fallback - looking for first rank 1")
            logger.debug("[ANSWER_BUILD] No location-matched rows, trying FALLBACK: first rank 1 + 2")
            for i, line in enumerate(lines):
                if re.match(r'^\s*1[\s\.]', line) or (line and line[0] == '1' and len(line) > 1 and line[1] in ' \t.'):
                    winner_line = line
                    print(f"[DEBUG] Phase 2: Accepted rank 1 at line {i}: {line[:80]}")
                    logger.debug(f"[ANSWER_BUILD] FALLBACK: Accepted first rank 1 at line {i}: {line[:80]}")
                    
                    # Look for rank 2
                    for j in range(i + 1, min(i + 10, len(lines))):
                        if re.match(r'^\s*2[\s\.]', lines[j]) or (lines[j] and lines[j][0] == '2' and len(lines[j]) > 1 and lines[j][1] in ' \t.'):
                            runner_line = lines[j]
                            print(f"[DEBUG] Phase 2: Found rank 2 at line {j}")
                            logger.debug(f"[ANSWER_BUILD] FALLBACK: Accepted rank 2 at line {j}: {lines[j][:80]}")
                            break
                    break
        
        if not winner_line:
            print(f"[DEBUG] ✗ FAILED: No rank 1 row found anywhere")
            logger.debug("[ANSWER_BUILD] Could not find ANY rank 1 row")
            return ""

        # Parse candidate lines
        print(f"[DEBUG] Parsing winner line...")
        logger.debug(f"[ANSWER_BUILD] Parsing winner line: {winner_line[:80]}")
        winner = self._parse_candidate_line(winner_line)
        print(f"[DEBUG] Parsed winner: {winner}")
        
        # Parse runner-up with fallback
        runner = None
        if runner_line:
            runner = self._parse_candidate_line(runner_line)
            if not runner or not runner.get('name'):
                print(f"[DEBUG] Runner-up parsing failed, trying emergency extraction...")
                runner = self._emergency_extract_candidate(runner_line)
                if runner and runner.get('name'):
                    print(f"[DEBUG] ✓ Emergency runner-up extraction succeeded")


        if not winner or not winner.get('name'):
            print(f"[DEBUG] ✗ Failed to parse winner: {winner}")
            logger.debug(f"[ANSWER_BUILD] Failed to parse winner: {winner}")
            # EMERGENCY FALLBACK: Try to extract data directly from raw line if parsing failed
            print(f"[DEBUG] Attempting emergency fallback extraction from raw line...")
            emergency_winner = self._emergency_extract_candidate(winner_line)
            if emergency_winner and emergency_winner.get('name'):
                print(f"[DEBUG] ✓ Emergency extraction succeeded: {emergency_winner}")
                winner = emergency_winner
            else:
                print(f"[DEBUG] ✗ Emergency extraction also failed")
                return ""

        print(f"[DEBUG] ✓ Successfully parsed winner: {winner}")
        logger.debug(f"[ANSWER_BUILD] Successfully parsed winner: {winner}")
        display_location = corrected_location if confidence >= 0.5 else location
        
        # Helper function to format votes with commas (handles string conversion)
        def format_votes(votes_str):
            try:
                return f"{int(float(votes_str)):,}"
            except (ValueError, TypeError):
                return str(votes_str)
        
        # Handle runner-up specific queries
        if is_runner_up_query:
            if not runner:
                print(f"[DEBUG] Runner-up query but no runner-up found")
                logger.debug("[ANSWER_BUILD] Runner-up query but no runner-up found")
                return f"Runner-up information not found for {display_location} in the document."
            return (
                f"Runner-up in {display_location}: {runner['name']} ({runner['party']}).\n\n"
                f"Votes: {format_votes(runner['votes'])}\n"
                f"Vote share: {runner['share']}%"
            )

        # Default: return winner info and runner-up if available with formatted output
        # Format as structured, visually clear answer
        answer = f"""🏆 **Winner in {display_location}**
  
**Name:** {winner['name']}  
**Party:** {winner['party']}  
**Total Votes:** {format_votes(winner['votes'])}  
**Vote Share:** {winner['share']}%
"""
        
        if runner and runner.get('name'):
            answer += f"""
**Runner-up:**
**Name:** {runner['name']}  
**Party:** {runner['party']}  
**Total Votes:** {format_votes(runner['votes'])}  
**Vote Share:** {runner['share']}%
"""
        
        print(f"[DEBUG] ✓ SUCCESS: Generated formatted answer")
        print(f"[DEBUG] ===== _build_factual_answer_from_chunks END =====\n")
        logger.debug(f"[ANSWER_BUILD] SUCCESS: Generated formatted answer")
        return answer

    def _extract_location(self, question: str) -> str:
        """Extract location name from constituency-style user queries."""
        match = re.search(r"(?:in|from)\s+([A-Za-z\s]+?)(?:\?|$)", question, re.IGNORECASE)
        if not match:
            return ""
        return re.sub(r"\s+", " ", match.group(1)).strip()



    def _parse_candidate_line(self, line: str) -> Dict[str, str]:
        """Parse a single result row from PDF-extracted text.
        
        More robust parsing: removes rank first, then parses the rest.
        Handles names with periods/dots and various spacing.
        Uses multiple fallback strategies if primary pattern fails.
        """
        if not line:
            return {}

        print(f"[PARSE] Input line: {line[:100]}")
        logger.debug(f"[PARSE] Input line: {line[:100]}")
        
        # Remove leading rank number (1, 1., 2, 2., etc)
        line_clean = re.sub(r'^\s*\d+[\.\s]+', '', line).strip()
        print(f"[PARSE] After removing rank: {line_clean[:100]}")
        logger.debug(f"[PARSE] After removing rank: {line_clean[:100]}")
        
        # STRATEGY 1: Primary pattern - "NAME MALE AGE CATEGORY PARTY ..."
        # NAME can have dots (like "THANGAMANI.P" or "M.VENKATACHALAM")
        pattern = re.compile(
            r"^(.+?)\s+(?:MALE|FEMALE)\s+(\d+)\s+(?:GENERAL|SC|ST)\s+(.+)",
            re.IGNORECASE,
        )
        match = pattern.match(line_clean)
        if not match:
            print(f"[PARSE] Primary pattern FAILED, trying fallback patterns...")
            logger.debug(f"[PARSE] Primary pattern failed, trying fallback")
            
            # FALLBACK 1: Maybe CATEGORY is missing, try "NAME MALE AGE PARTY ..."
            fallback1 = re.compile(
                r"^(.+?)\s+(?:MALE|FEMALE)\s+(\d+)\s+([A-Z][A-Z0-9]*)\s+(.+)",
                re.IGNORECASE,
            )
            match = fallback1.match(line_clean)
            if match:
                print(f"[PARSE] ✓ Fallback1 matched!")
                name = match.group(1).strip()
                age = match.group(2)
                party = match.group(3).strip()
                rest = match.group(4)
            else:
                print(f"[PARSE] ✗ Fallback1 also failed, returning empty")
                return {}

        if match:  # If primary pattern matched or fallback succeeded
            if not 'name' in locals() or not 'party' in locals():  # Only run if not already set by fallback
                name = match.group(1).strip()
                age = match.group(2)
                rest = match.group(3)  # Everything after category
                
                # Extract party (first word)
                party_match = re.match(r'^([A-Z]+|\w+)\s+', rest)
                if party_match:
                    party = party_match.group(1).strip()
                    rest = rest[len(party_match.group(0)):].strip()
                else:
                    # No party found, return empty
                    print(f"[PARSE] Could not extract party from: {rest[:50]}")
                    logger.debug(f"[PARSE] Could not extract party from: {rest}")
                    return {}
            
            print(f"[PARSE] Extracted: name='{name}', party='{party}'")
            logger.debug(f"[PARSE] name='{name}', party='{party}', rest='{rest[:60]}'")
            
            # Extract all numbers  
            number_pattern = re.findall(r'\d+(?:\.\d+)?', rest)
            
            if not number_pattern:
                print(f"[PARSE] No numbers found in rest: '{rest[:50]}'")
                logger.debug(f"[PARSE] No numbers found in rest")
                return {}
            
            # Extract votes and percentage
            # Numbers are typically: [general_votes, postal_votes, total_votes, percentage]
            # So we want the third-to-last number (total) and last number (percentage)
            votes = "N/A"
            percentage = "N/A"
            
            # Try to find percentage (should be last number between 0-100)
            for num in reversed(number_pattern):
                try:
                    val = float(num)
                    if 0 <= val <= 100:
                        percentage = num
                        break
                except:
                    pass
            
            # Use the largest number before percentage as total votes
            if len(number_pattern) >= 2:
                # Get all numbers and find the largest one (likely total votes)
                sorted_nums = sorted([(float(n), n) for n in number_pattern if '.' not in n], reverse=True)
                if sorted_nums:
                    votes = sorted_nums[0][1]
            elif number_pattern:
                votes = number_pattern[0]
            
            result = {
                "name": name,
                "party": party,
                "votes": votes,
                "share": percentage,
            }
            
            print(f"[PARSE] ✓ Final result: {result}")
            logger.debug(f"[PARSE] Final result: {result}")
            return result
        
        return {}
    
    def _emergency_extract_candidate(self, line: str) -> Dict[str, str]:
        """Emergency fallback: extract candidate data directly from raw line.
        
        This is used when structured parsing fails but we still have data.
        Tries to extract name, party, votes, and percentage from the raw line.
        """
        if not line:
            return {}
        
        print(f"[EMERGENCY] Attempting extraction from: {line[:80]}")
        
        # Remove rank number first
        line_clean = re.sub(r'^\s*\d+[\.\s]+', '', line).strip()
        
        # Try to extract text and numbers
        # Pattern: Text (name + party) followed by numbers
        text_part = re.match(r'^([A-Za-z\s\.]+?)(\s+\d)', line_clean)
        if not text_part:
            print(f"[EMERGENCY] Could not extract text part")
            return {}
        
        text = text_part.group(1).strip()
        rest = line_clean[len(text):].strip()
        
        # Split text: name is first part, party is everything after gender/age mention
        # Simple heuristic: last word or last 2-3 words are likely party abbreviation
        text_words = text.split()
        if len(text_words) < 2:
            print(f"[EMERGENCY] Not enough words")
            return {}
        
        # Party is typically the last word(s) or a known party abbreviation
        # If we see "MALE", "FEMALE", that's not the party
        name_words = []
        for word in text_words:
            if word.upper() not in ['MALE', 'FEMALE']:
                name_words.append(word)
            else:
                break
        
        if not name_words:
            print(f"[EMERGENCY] Could not extract name")
            return {}
        
        name = ' '.join(name_words)
        
        # Extract party (try to find known party abbreviations)
        party = text_words[-1] if text_words else "UNKNOWN"
        
        # Extract numbers from rest
        numbers = re.findall(r'\d+(?:\.\d+)?', rest)
        
        votes = "N/A"
        percentage = "N/A"
        
        if len(numbers) >= 2:
            # Percentage is the last number (0-100)
            for num in reversed(numbers):
                try:
                    if 0 <= float(num) <= 100:
                        percentage = num
                        break
                except:
                    pass
            
            # Total votes is the largest number
            sorted_nums = sorted([(float(n), n) for n in numbers if '.' not in n], reverse=True)
            if sorted_nums:
                votes = sorted_nums[0][1]
        elif numbers:
            votes = numbers[0]
        
        result = {
            "name": name,
            "party": party,
            "votes": votes,
            "share": percentage,
        }
        
        print(f"[EMERGENCY] ✓ Extracted: {result}")
        return result
    
    def _get_fuzzy_match(self, location: str, threshold: float = 0.5) -> str:
        """
        Find a close match for location using advanced fuzzy matching.
        Handles: 1-2 letter typos, deletions, insertions, substitutions.
        Strategy: Check Levenshtein distance FIRST (most accurate for typos),
        then fall back to fuzzy string matching.
        """
        location_lower = location.lower().strip()
        
        if not location_lower:
            return ""
        
        # Strategy 1: Levenshtein distance FIRST (most reliable for typos)
        # This catches cases like "kumarabalayam" → "kumarapalayam"
        best_match = ""
        best_distance = float('inf')
        
        for constituency in self.KNOWN_CONSTITUENCIES:
            distance = self._levenshtein_distance(location_lower, constituency)
            
            # Be more aggressive: allow up to 2 edits for any word
            if distance < best_distance and distance <= 2:
                best_distance = distance
                best_match = constituency
        
        if best_match:
            logger.debug(f"Fuzzy match (levenshtein): '{location_lower}' → '{best_match}' (distance={best_distance})")
            return best_match
        
        # Strategy 2: Primary fuzzy match with low threshold
        matches = get_close_matches(location_lower, self.KNOWN_CONSTITUENCIES, n=3, cutoff=threshold)
        if matches:
            logger.debug(f"Fuzzy match (primary): '{location_lower}' → '{matches[0]}'")
            return matches[0]
        
        # Strategy 3: Substring match (partial name match)
        for constituency in self.KNOWN_CONSTITUENCIES:
            if len(location_lower) >= 4:  # Only for longer queries
                if location_lower in constituency or constituency in location_lower:
                    logger.debug(f"Fuzzy match (substring): '{location_lower}' → '{constituency}'")
                    return constituency
        
        logger.debug(f"No fuzzy match found for '{location_lower}'")
        return ""
    
    def _levenshtein_distance(self, s1: str, s2: str) -> int:
        """Calculate Levenshtein distance (edit distance) between two strings."""
        if len(s1) < len(s2):
            return self._levenshtein_distance(s2, s1)
        
        if len(s2) == 0:
            return len(s1)
        
        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        
        return previous_row[-1]
    
    def _reflect_node(self, state: RAGState) -> Dict[str, Any]:
        """Reflect node: evaluate answer quality."""
        logger.info("Reflect node - Evaluating answer")
        
        context_text = self._format_context(state.retrieved_chunks)
        
        if DEMO_MODE:
            # Demo mode: mock reflection
            reflection_text = "REFLECTION STATUS: SUFFICIENT\n\nAnswer Evaluation:\n- Relevance: The answer directly addresses the user's question using retrieved context\n- Completeness: Multiple aspects of the topic are covered with proper depth\n- Accuracy: Information is grounded in the source documents\n- Clarity: The response is well-structured and comprehensible\n\nConclusion: This answer effectively addresses the query with sufficient evidence from the knowledge base."
            is_sufficient = True
            score = 0.85
        else:
            # Create reflection prompt
            reflection_prompt = REFLECTION_PROMPT.format(
                question=state.user_question,
                context=context_text,
                answer=state.current_answer
            )
            
            # Get reflection from LLM
            reflection_response = self.llm.invoke([
                SystemMessage(content="You are an expert evaluator of answer quality."),
                HumanMessage(content=reflection_prompt)
            ])
            
            reflection_text = reflection_response.content
            
            # Determine if answer is sufficient
            is_sufficient = "SUFFICIENT" in reflection_text.upper()
            score = 0.8 if is_sufficient else 0.5
        
        logger.info(f"Reflection result - Sufficient: {is_sufficient}, Score: {score}")
        
        return {
            "reflection_feedback": reflection_text,
            "reflection_score": score,
            "iteration_count": state.iteration_count + 1,
            "corrected_location": state.corrected_location,  # PRESERVE from retrieve node
            "correction_confidence": state.correction_confidence,  # PRESERVE from retrieve node
        }
    
    def _should_refine(self, state: RAGState) -> str:
        """Decide whether to refine or output."""
        is_sufficient = (state.reflection_score or 0.0) >= 0.75
        max_iterations_reached = state.iteration_count >= MAX_REFLECTION_ITERATIONS
        
        if is_sufficient or max_iterations_reached:
            logger.info("Answer is sufficient or max iterations reached - moving to output")
            return "output"
        else:
            logger.info("Answer needs refinement - iterating again")
            return "refine"
    
    def _output_node(self, state: RAGState) -> Dict[str, Any]:
        """Output node: prepare final answer."""
        logger.info("Output node - Preparing final answer")
        
        # Use current answer as final answer if not already set
        final_answer = state.final_answer or state.current_answer
        
        # Add correction note if a location was corrected
        if state.corrected_location and state.correction_confidence > 0.7:
            # Extract the original location from the question
            original_location = self._extract_location(state.user_question)
            
            if original_location and original_location.lower() != state.corrected_location.lower():
                correction_note = f"\n\n📍 **Note:** I understood you're asking about *{state.corrected_location.title()}* " \
                                 f"(you typed \"{original_location}\"). " \
                                 f"Confidence: {state.correction_confidence:.1%}\n"
                
                if final_answer:
                    final_answer = final_answer + correction_note
                else:
                    final_answer = correction_note
        
        return {
            "final_answer": final_answer,
        }
    
    def _format_context(self, chunks: List) -> str:
        """Format retrieved chunks into context string."""
        if not chunks:
            return "No relevant context found."
        
        formatted = ""
        for i, chunk in enumerate(chunks, 1):
            formatted += f"[Chunk {i}] (Score: {chunk.score:.2%})\n"
            formatted += f"{chunk.content}\n\n"
        
        return formatted
    
    def run(self, question: str) -> Dict[str, Any]:
        """
        Run the agent on a question.
        
        Args:
            question: The user's question
            
        Returns:
            Dictionary containing the full state and results
        """
        logger.info("=" * 60)
        logger.info(f"Question: {question}")
        logger.info("=" * 60)
        
        # Create initial state
        initial_state = RAGState(
            user_question=question,
            messages=[],
            retrieved_chunks=[],
            tool_calls=[],
            iteration_count=0,
        )
        
        # Run the graph
        final_state = self.graph.invoke(initial_state)
        
        logger.info("=" * 60)
        logger.info("Agent Execution Complete")
        logger.info("=" * 60)
        
        return final_state


# Create singleton instance
_agent_instance = None


def get_agent() -> ElectionAgent:
    """Get or create the agent singleton instance."""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = ElectionAgent()
    return _agent_instance


if __name__ == "__main__":
    # Example usage
    logging.basicConfig(level=logging.INFO)
    
    agent = get_agent()
    
    test_question = "What are the key demographic shifts mentioned in the election data?"
    result = agent.run(test_question)
    
    print("\n" + "=" * 80)
    print("FINAL ANSWER:")
    print("=" * 80)
    print(result.get("final_answer", "No answer generated"))
    
    if result.get("tool_calls"):
        print("\nTools Called:")
        for tool_call in result["tool_calls"]:
            print(f"  - {tool_call}")
    
    print(f"\nReflection Score: {result.get('reflection_score', 'N/A')}")
    print(f"Iterations: {result.get('iteration_count', 'N/A')}")
