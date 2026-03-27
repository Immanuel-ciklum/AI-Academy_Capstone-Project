"""
Gradio web interface for the TN Election Results - 2021 system.
Lightweight alternative to Streamlit with full transparency into agent reasoning.
"""

import gradio as gr
import logging
from typing import Tuple
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from pipeline.agent import get_agent
from pipeline.data_prep import DataPreparation

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global state
agent = None
agent_initialized = False


def initialize_agent() -> str:
    """Initialize the agent and vector database."""
    global agent, agent_initialized
    
    try:
        logger.info("Initializing agent...")
        agent = get_agent()
        agent_initialized = True
        
        # Get database stats
        data_prep = DataPreparation()
        stats = data_prep.get_collection_stats()
        
        return f"""✓ Agent initialized successfully!

Database Stats:
- Documents: {stats['num_documents']}
- Embedding Model: {stats['embedding_model']}
- Chunk Size: {stats['chunk_size']}

Ready to answer questions about elections!"""
    
    except Exception as e:
        logger.error(f"Initialization error: {e}")
        return f"❌ Error initializing agent: {str(e)}"


def process_question(question: str) -> Tuple[str, str, str, str, str]:
    """
    Process a user question through the agentic RAG system.
    
    Returns:
        Tuple of (answer, tool_calls, retrieved_context, reflection, iteration_info)
    """
    if not agent_initialized or agent is None:
        return (
            "❌ Agent not initialized. Click 'Initialize Agent' first.",
            "", "", "", ""
        )
    
    if not question.strip():
        return ("Please ask a question.", "", "", "", "")
    
    try:
        logger.info(f"Processing question: {question}")
        result = agent.run(question)
        
        # Extract components
        answer = result.get("final_answer", "No answer generated")
        
        # Format tool calls
        tool_calls = "No tool calls made"
        if result.get("tool_calls"):
            tool_calls = "\n".join([f"• {call}" for call in result["tool_calls"]])
        
        # Format retrieved context
        context = "No context retrieved"
        if result.get("retrieved_chunks"):
            context_parts = []
            for i, chunk in enumerate(result["retrieved_chunks"], 1):
                score = chunk.score if hasattr(chunk, 'score') else 0.0
                content = chunk.content if hasattr(chunk, 'content') else str(chunk)
                context_parts.append(
                    f"**Chunk {i}** (Relevance: {score:.1%})\n{content[:300]}..."
                )
            context = "\n\n---\n\n".join(context_parts)
        
        # Format reflection
        reflection = "No reflection available"
        if result.get("reflection_feedback"):
            score = result.get("reflection_score", 0.0)
            reflection = f"**Score: {score:.1%}**\n\n{result['reflection_feedback']}"
        
        # Iteration info
        iterations = result.get("iteration_count", 0)
        iteration_info = f"Iterations: {iterations}/3"
        
        return (answer, tool_calls, context, reflection, iteration_info)
    
    except Exception as e:
        logger.error(f"Error processing question: {e}")
        return (
            f"❌ Error: {str(e)}",
            "", "", "", ""
        )


# ============================================================================
# Gradio Interface
# ============================================================================

with gr.Blocks(title="TN Election Results - 2021") as demo:
    
    gr.Markdown("# 🗳️ TN Election Results - 2021")
    gr.Markdown("*Interactive Q&A about elections using retrieval-augmented generation and agentic AI*")
    
    gr.Markdown("""
    **📌 Supported Query Types:**
    - By Constituency: "Who won in Kumarapalayam?" (supports typos)
    - General Election Questions: "What are the main polling methods?"
    """)
    
    with gr.Row():
        with gr.Column(scale=2):
            # Input section
            question_input = gr.Textbox(
                label="Ask a question about elections",
                placeholder="e.g., 'Who won in Kumarapalayam?' or 'What are the main polling methods?'",
                lines=3
            )
            
            with gr.Row():
                init_btn = gr.Button("🚀 Initialize Agent", variant="primary", scale=1)
                submit_btn = gr.Button("📤 Get Answer", variant="primary", scale=1)
        
        with gr.Column(scale=1):
            # Status section
            status_display = gr.Textbox(
                label="System Status",
                value="Ready. Click 'Initialize Agent' to start.",
                interactive=False,
                lines=8
            )
    
    gr.Markdown("---")
    
    with gr.Tabs():
        with gr.TabItem("📝 Answer"):
            answer_output = gr.Markdown(
                value="*Questions will appear here after initialization*",
                label="Final Answer"
            )
        
        with gr.TabItem("🔧 Tool Calls"):
            tools_output = gr.Markdown(
                value="*Tool calls will be shown here*",
                label="Tool Calls"
            )
        
        with gr.TabItem("📚 Retrieved Context"):
            context_output = gr.Markdown(
                value="*Retrieved document chunks will appear here*",
                label="Retrieved Context"
            )
        
        with gr.TabItem("🤔 Reflection"):
            reflection_output = gr.Markdown(
                value="*Agent reflection and self-evaluation will appear here*",
                label="Reflection & Evaluation"
            )
        
        with gr.TabItem("📊 Stats"):
            iteration_output = gr.Markdown(
                value="*Iteration statistics will appear here*",
                label="Iteration Stats"
            )
    
    gr.Markdown("---")
    
    gr.Markdown("""
    ## How to Use
    
    1. **Initialize Agent**: Click the "🚀 Initialize Agent" button to load the model and vector database
    2. **Ask Questions**: Type your question in the text box and click "📤 Get Answer"
    3. **Explore Results**: Switch between tabs to see:
       - **Answer**: The final response from the agent
       - **Tool Calls**: Which retrieval operations were performed
       - **Retrieved Context**: The document chunks that informed the answer
       - **Reflection**: The agent's self-evaluation of answer quality
       - **Stats**: Iteration and performance metrics
    
    ## Example Questions
    - "What are the main polling methods described?"
    - "How do demographic shifts affect election outcomes?"
    - "What statistical methods are used in the analysis?"
    """)
    
    # Event handlers
    init_btn.click(
        fn=initialize_agent,
        outputs=[status_display]
    )
    
    submit_btn.click(
        fn=process_question,
        inputs=[question_input],
        outputs=[answer_output, tools_output, context_output, reflection_output, iteration_output]
    )


if __name__ == "__main__":
    import os
    port = int(os.getenv("GRADIO_SERVER_PORT", "7870"))  # Use port 7870
    logger.info("Starting Gradio Election RAG Interface...")
    demo.launch(
        server_name="127.0.0.1",
        server_port=port,
        share=False,
        show_error=True,
        theme=gr.themes.Soft()
    )
