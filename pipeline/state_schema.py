"""
LangGraph state schema for the TN Election Results - 2021 system.
Defines the structure of data flowing through the agent.
"""

from typing import List, Optional, Dict, Any
from langchain_core.messages import BaseMessage
from pydantic import BaseModel, Field


class DocumentChunk(BaseModel):
    """Represents a single chunk from the election document."""
    content: str = Field(description="The text content of the chunk")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Metadata (page, section, etc.)")
    score: float = Field(default=0.0, description="Relevance score from retrieval")


class RAGState(BaseModel):
    """
    State schema for the LangGraph RAG workflow.
    Manages all data flowing through the agentic system.
    """
    
    # Input
    user_question: str = Field(description="The user's question")
    
    # Messages and reasoning
    messages: List[BaseMessage] = Field(
        default_factory=list,
        description="Conversation history (LangChain messages)"
    )
    
    # Retrieval context
    retrieved_chunks: List[DocumentChunk] = Field(
        default_factory=list,
        description="Chunks retrieved from the knowledge base"
    )
    
    # Location correction (for handling typos/misspellings)
    corrected_location: Optional[str] = Field(
        default=None,
        description="Corrected constituency name if user made a typo"
    )
    correction_confidence: float = Field(
        default=0.0,
        description="Confidence score for the location correction (0-1)"
    )
    
    # Generated content
    current_answer: Optional[str] = Field(
        default=None,
        description="The current generated answer"
    )
    
    # Reflection and refinement
    reflection_feedback: Optional[str] = Field(
        default=None,
        description="Reflection module's evaluation of the answer"
    )
    reflection_score: Optional[float] = Field(
        default=None,
        description="Score indicating answer quality (0-1)"
    )
    
    # Iteration tracking
    iteration_count: int = Field(
        default=0,
        description="Number of refinement iterations"
    )
    
    # Final output
    final_answer: Optional[str] = Field(
        default=None,
        description="The final answer after reflection/refinement"
    )
    
    # Metadata
    tool_calls: List[str] = Field(
        default_factory=list,
        description="Log of tool invocations for transparency"
    )
    
    class Config:
        """Pydantic config."""
        arbitrary_types_allowed = True


class ToolCall(BaseModel):
    """Represents a single tool invocation."""
    tool_name: str = Field(description="Name of the tool called")
    input_params: Dict[str, Any] = Field(description="Parameters passed to the tool")
    timestamp: str = Field(description="ISO timestamp of the call")
