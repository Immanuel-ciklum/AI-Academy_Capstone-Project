"""
Centralized prompt templates for the TN Election Results - 2021 system.
"""

# ============================================================================
# System Prompts
# ============================================================================

SYSTEM_PROMPT = """You are an expert analyst on election systems and polling methods. 
You have access to a knowledge base containing detailed information about elections.

When answering questions:
1. Use the retrieved context to provide accurate, grounded answers
2. Cite specific sections or concepts from the document
3. If the context doesn't contain relevant information, acknowledge this clearly
4. Be precise and avoid speculation beyond the provided context"""

# ============================================================================
# Retrieval Prompts
# ============================================================================

RETRIEVAL_PROMPT = """Given the user's question, retrieve the most relevant sections from the election knowledge base.

User Question: {question}

Focus on finding context that directly addresses the question."""

# ============================================================================
# Reflection Prompts
# ============================================================================

REFLECTION_PROMPT = """Evaluate the quality of the generated answer based on the retrieved context.

User Question: {question}

Retrieved Context:
{context}

Generated Answer:
{answer}

Evaluation Criteria:
1. Does the answer directly address the user's question?
2. Is the answer grounded in the retrieved context?
3. Are there any unsupported claims or speculations?
4. Is the answer clear and well-structured?

Respond with:
- SUFFICIENT: if the answer adequately addresses the question with proper grounding
- NEEDS_REFINEMENT: if the answer needs more context or clarification

Also provide a brief explanation for your evaluation."""

# ============================================================================
# Tool Descriptions
# ============================================================================

SEARCH_TOOL_DESCRIPTION = """Search the election knowledge base for information relevant to the user's question.
Returns the most relevant text chunks from the document."""

WEB_SEARCH_TOOL_DESCRIPTION = """Fallback web search tool (optional) if the knowledge base lacks required information."""
