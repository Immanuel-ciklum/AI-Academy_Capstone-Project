"""
Streamlit web application for the TN Election Results - 2021 system.
Provides an interactive chat interface with transparency into agent reasoning.
"""

import streamlit as st
import logging
from typing import Dict, Any
import sys
from pathlib import Path

# Add the project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from pipeline.agent import get_agent
from pipeline.data_prep import DataPreparation
from pipeline.config import CHROMA_DB_PATH

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================================
# Streamlit Configuration
# ============================================================================
st.set_page_config(
    page_title="TN Election Results - 2021",
    page_icon="🗳️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom styling
st.markdown("""
    <style>
    .main { max-width: 1200px; }
    .stTabs [data-baseweb="tab-list"] button { font-weight: bold; }
    .agent-message { background-color: #e8f4f8; padding: 12px; border-radius: 8px; }
    .user-message { background-color: #f0f0f0; padding: 12px; border-radius: 8px; }
    .tool-call { background-color: #fff4e6; padding: 10px; border-radius: 6px; font-size: 0.9em; }
    .reflection { background-color: #f0e6ff; padding: 10px; border-radius: 6px; font-size: 0.9em; }
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# Session State Management
# ============================================================================
if "agent_initialized" not in st.session_state:
    st.session_state.agent_initialized = False
    st.session_state.agent = None
    st.session_state.chat_history = []

if "data_prep_initialized" not in st.session_state:
    st.session_state.data_prep_initialized = False


# ============================================================================
# Helper Functions
# ============================================================================
def initialize_agent():
    """Initialize the agent."""
    try:
        with st.spinner("Initializing agent..."):
            st.session_state.agent = get_agent()
            st.session_state.agent_initialized = True
            st.success("✓ Agent initialized successfully")
    except Exception as e:
        st.error(f"Failed to initialize agent: {e}")
        logger.error(f"Agent initialization error: {e}")


def process_question(question: str) -> Dict[str, Any]:
    """
    Process a user question through the agent.
    
    Args:
        question: The user's question
        
    Returns:
        Agent result dictionary
    """
    if not st.session_state.agent_initialized:
        st.error("Agent not initialized. Please initialize first.")
        return None
    
    with st.spinner("Processing question..."):
        try:
            result = st.session_state.agent.run(question)
            return result
        except Exception as e:
            st.error(f"Error processing question: {e}")
            logger.error(f"Question processing error: {e}")
            return None


def display_result(result: Dict[str, Any]):
    """Display the agent result with transparency."""
    if result is None:
        return
    
    # Display tool calls
    if result.get("tool_calls"):
        with st.expander("🔧 Tool Calls", expanded=False):
            for tool_call in result["tool_calls"]:
                st.markdown(f"<div class='tool-call'>{tool_call}</div>", unsafe_allow_html=True)
    
    # Display reflection
    if result.get("reflection_feedback"):
        with st.expander("🤔 Reflection & Evaluation", expanded=False):
            st.markdown(f"<div class='reflection'>{result['reflection_feedback']}</div>", unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Reflection Score", f"{result.get('reflection_score', 0):.2%}")
            with col2:
                st.metric("Iterations", result.get("iteration_count", 0))
    
    # Display retrieved context
    if result.get("retrieved_chunks"):
        with st.expander("📚 Retrieved Context", expanded=False):
            for i, chunk in enumerate(result["retrieved_chunks"], 1):
                st.markdown(f"**Chunk {i}** (Relevance: {chunk.score:.2%})")
                st.text(chunk.content[:300] + "..." if len(chunk.content) > 300 else chunk.content)
                st.divider()
    
    # Display final answer
    st.markdown("### Final Answer")
    st.markdown(f"<div class='agent-message'>{result.get('final_answer', 'No answer generated')}</div>", 
                unsafe_allow_html=True)


# ============================================================================
# Main UI Layout
# ============================================================================
st.title("🗳️ TN Election Results - 2021")
st.markdown("**Capstone Project** — Interactive Q&A about Election Systems using RAG and Agentic AI")

# Sidebar for setup and info
with st.sidebar:
    st.header("⚙️ Setup & Configuration")
    
    if not st.session_state.agent_initialized:
        if st.button("🚀 Initialize Agent", key="init_agent", use_container_width=True):
            initialize_agent()
    else:
        st.success("✓ Agent Ready")
    
    st.divider()
    
    st.header("📋 System Info")
    st.info(f"""
    **Configuration:**
    - LLM: OpenAI GPT-4o
    - Vector DB: ChromaDB
    - Embedding Model: sentence-transformers
    - Temperature: 0.2 (low for consistency)
    """)
    
    if st.button("📊 View Collection Stats", use_container_width=True):
        try:
            from pipeline.data_prep import DataPreparation
            data_prep = DataPreparation()
            stats = data_prep.get_collection_stats()
            with st.expander("Collection Statistics", expanded=True):
                for key, value in stats.items():
                    st.text(f"{key}: {value}")
        except Exception as e:
            st.warning(f"Could not retrieve stats: {e}")
    
    st.divider()
    
    st.header("📖 Help")
    with st.expander("How to Use"):
        st.markdown("""
        1. **Initialize Agent**: Click the button above to load the RAG system
        2. **Ask Questions**: Type your question in the chat interface
        3. **Review Process**: Expand sections to see tool calls, reflection, and context
        4. **Interpret Results**: The agent shows its reasoning transparently
        
        **Example Questions:**
        - How do polling methods reflect demographic shifts?
        - What are the key differences in election systems?
        - Explain the demographic trends mentioned in the document.
        """)


# Main chat interface
st.header("💬 Chat with the Election Expert")

if not st.session_state.agent_initialized:
    st.warning("⚠️ Please initialize the agent using the button in the sidebar first.")
else:
    # Display chat history
    for message in st.session_state.chat_history:
        if message["role"] == "user":
            st.markdown(f"<div class='user-message'><b>You:</b> {message['content']}</div>", 
                       unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='agent-message'><b>Agent:</b></div>", unsafe_allow_html=True)
            display_result(message["content"])
    
    # Chat input
    col1, col2 = st.columns([0.9, 0.1])
    with col1:
        user_input = st.text_input(
            "Ask a question about the election:",
            placeholder="e.g., What polling methods are discussed?",
            key="user_input"
        )
    
    with col2:
        submit_button = st.button("📤 Send", use_container_width=True)
    
    # Process user input
    if submit_button and user_input:
        # Add user message to history
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_input
        })
        
        # Get agent response
        result = process_question(user_input)
        
        if result:
            # Add agent response to history
            st.session_state.chat_history.append({
                "role": "agent",
                "content": result
            })
            
            # Rerun to display the new message
            st.rerun()

# ============================================================================
# Footer
# ============================================================================
st.divider()
st.markdown("""
    <div style='text-align: center; color: #666; font-size: 0.9em;'>
    <p>TN Election Results 2021 • RAG System Built with LangChain, LangGraph, ChromaDB & Streamlit</p>
    <p><em>Capstone Project Demonstrating: Tool-Calling, Self-Reflection, RAG, and Agentic AI</em></p>
    </div>
""", unsafe_allow_html=True)
