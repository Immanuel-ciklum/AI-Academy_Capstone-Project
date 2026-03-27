# Setup Instructions - TN Election Results - 2021

Complete step-by-step guide to get the system running.

## Prerequisites

- Python 3.10 or higher
- Git
- OpenAI API key (for gpt-4o access)
- Election.pdf file (place in project root)

## Step 1: Clone and Navigate to Project

```bash
cd path/to/cik-elec
```

## Step 2: Create Virtual Environment

**Windows:**
```bash
python -m venv venv
.\venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

## Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This installs:
- `langchain` & `langgraph` - Agentic orchestration
- `langchain-openai` - OpenAI integration
- `chromadb` - Vector database
- `sentence-transformers` - Embeddings
- `streamlit` - UI framework
- `pypdf` - PDF parsing
- `ragas` - Optional evaluation
- `python-dotenv` - Environment variables

**Verify installation:**
```bash
pip list | grep -E "langchain|chromadb|streamlit"
```

## Step 4: Configure API Keys

Create a `.env` file in the project root:

```bash
# Copy the template
copy .env.example .env
# or on macOS/Linux:
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=sk-your-actual-key-here
```

### Getting an OpenAI API Key

1. Go to https://platform.openai.com/api-keys
2. Click "Create new secret key"
3. Copy the key (you won't see it again!)
4. Paste into `.env` file

## Step 5: Prepare Election Data

Place your `Election.pdf` file in the project root directory.

```bash
# Verify file exists
ls -la Election.pdf  # macOS/Linux
dir Election.pdf     # Windows
```

Then run the data preparation pipeline:

```bash
python -m pipeline.data_prep
```

### Expected Output

```
INFO - Initializing DataPreparation
INFO - Loading embedding model: sentence-transformers/all-MiniLM-L6-v2
INFO - Initializing ChromaDB at ./chroma_db
INFO - Parsing PDF: Election.pdf
INFO - PDF has 47 pages
INFO - Chunking text (size=1000, overlap=200)
INFO - Created 450 chunks from text
INFO - Embedding 450 chunks
INFO - Storing embeddings in ChromaDB collection: election_documents
INFO - Successfully stored 450 chunks in ChromaDB
```

This step:
- Parses your Election.pdf
- Creates semantic chunks (1000 characters with 200 char overlap)
- Generates embeddings using sentence-transformers
- Stores vectors in local `chroma_db/` directory

**Time estimate:** 2-5 minutes depending on PDF size

## Step 6: Launch the Streamlit Demo

```bash
streamlit run app.py
```

This will:
1. Start a local Streamlit server
2. Open browser to `http://localhost:8501`
3. Display the interactive demo interface

You should see:
- "🗳️ Election Agentic RAG System" title
- Chat interface
- Setup sidebar with "Initialize Agent" button

## Step 7: Initialize and Test

1. Click **"🚀 Initialize Agent"** in the sidebar
2. Wait for message: "✓ Agent initialized successfully"
3. Ask a question:
   ```
   "What are the main polling methods described?"
   ```
4. Expand sections to see:
   - Tool calls (retrieval operations)
   - Retrieved context (with relevance scores)
   - Reflection & evaluation (answer quality)

## Step 8: Run Evaluation (Optional)

Test the system's accuracy:

```bash
python eval/evaluation.py
```

This will:
- Run 5 standard evaluation questions
- Measure context precision, faithfulness, relevance
- Generate `evaluation_report.json` with detailed scores

---

## Troubleshooting

### "ModuleNotFoundError: No module named..."

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### "OPENAI_API_KEY not configured"

```bash
# Check .env file exists
ls .env  # macOS/Linux
dir .env # Windows

# Verify key is correct
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(os.getenv('OPENAI_API_KEY')[:20]+'...')"
```

### "ChromaDB collection not found"

```bash
# Re-run data preparation
rm -rf chroma_db/  # Remove old database
python -m pipeline.data_prep  # Regenerate
```

### "Streamlit won't start"

```bash
# Check if port 8501 is in use
# Use a different port:
streamlit run app.py --server.port 8502
```

### "PDF parsing fails"

```bash
# Check PDF is valid and readable
python -c "from pypdf import PdfReader; r=PdfReader('Election.pdf'); print(f'Pages: {len(r.pages)}')"
```

---

## Project Structure After Setup

```
cik-elec/
├── .env                              ← Your OpenAI key (create this!)
├── Election.pdf                      ← Your input PDF
├── chroma_db/                        ← Vector database (auto-created)
│   ├── data/
│   └── metadata/
├── pipeline/
│   ├── config.py
│   ├── prompts.py
│   ├── state_schema.py
│   ├── data_prep.py
│   ├── rag_tools.py
│   └── agent.py
├── eval/
│   └── evaluation.py
├── app.py
├── README.md
├── requirements.txt
└── ...other files...
```

---

## Quick Commands

```bash
# Activate virtual environment
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Run the demo
streamlit run app.py

# Run evaluation
python eval/evaluation.py

# Or use the Makefile
make run      # Start app
make eval     # Run evaluation
make setup    # Complete setup
```

---

## Next Steps

1. ✅ Verify data is loaded: Open Streamlit app and check collection stats
2. ✅ Test with different questions
3. ✅ Review the code comments in `pipeline/agent.py` to understand the workflow
4. ✅ Record a demo video (see DEMO_INSTRUCTIONS.md)
5. ✅ Run evaluation to get metrics for your report

---

## Support

For detailed architecture info, see `README.md`
For demo video instructions, see `DEMO_INSTRUCTIONS.md`
For configuration options, see `pipeline/config.py`

Good luck! 🚀
