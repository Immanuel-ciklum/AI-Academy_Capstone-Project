# TN Election Results - UI Access & Quick Start Guide

## 🚀 Quick Access

### Access the Interface
```
http://127.0.0.1:7875
```

**Browser**: Chrome, Firefox, Safari, Edge (any modern browser)

---

## 📋 Step-by-Step Instructions

### Step 1: Start the Server

#### On Windows (PowerShell):
```powershell
Set-Location "c:\Immanuel\AI prompt\Capstone project\cik-elec"
.venv\Scripts\python.exe app_gradio.py
```

#### On Windows (Command Prompt):
```cmd
cd c:\Immanuel\AI prompt\Capstone project\cik-elec
python app_gradio.py
```

#### Expected Output:
```
INFO:__main__:Starting Gradio Election RAG Interface...
INFO:httpx:HTTP Request: HEAD https://huggingface.co/...
* Running on local URL:  http://127.0.0.1:7875
* To create a public link, set `share=True` in `launch()`.
```

### Step 2: Wait for Server Ready
- ⏳ First startup: 5-10 seconds
- 📦 Loads: Vector database, embeddings, LLM model
- ✅ Status: Look for "Running on local URL"

### Step 3: Open Browser
1. Click link: `http://127.0.0.1:7875`
2. Or copy-paste into address bar
3. Wait for interface to load (~2-3 seconds)

### Step 4: Initialize the Agent
1. Click **🚀 Initialize Agent** button
2. Wait for status message (5-10 seconds)
3. Look for: "✓ Agent initialized successfully!"
4. See database stats displayed

### Step 5: Ask Your Question
1. Type in the text box: `"Who won in Kumarapalayam?"`
2. Click **📤 Get Answer** button
3. Wait for response (2-5 seconds)
4. Review results in 5 output sections

---

## 🎯 UI Components Explained

### Input Section
```
┌─────────────────────────────────────────────────────────┐
│ Ask a question about elections                          │
│ e.g., 'Who won in Kumarapalayam?'                      │
│ [                                                       │
│  Write your question here...                            │
│                                                         │
│ ]                                                       │
│                                                         │
│ [🚀 Initialize Agent]  [📤 Get Answer]                │
└─────────────────────────────────────────────────────────┘
```

### Output Sections (Left to Right)
```
┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐
│   Answer    │  │  Tool Calls │  │  Retrieved Context  │
├─────────────┤  ├─────────────┤  ├─────────────────────┤
│ Who won:    │  │ • search_db │  │ Chunk 1 (95%)       │
│             │  │ • fallback  │  │ Chunk 2 (87%)       │
│ Winner Name │  │ • refine    │  │ Chunk 3 (82%)       │
│ Party: AIADMK│  │             │  │                     │
└─────────────┘  └─────────────┘  └─────────────────────┘

┌──────────────────────────┐  ┌──────────────┐
│  Reflection Feedback     │  │ Iteration    │
├──────────────────────────┤  │ Information  │
│ Score: 0.92/1.0         │  ├──────────────┤
│ Quality Assessment:      │  │ Iterations:  │
│ • Relevant: ✓           │  │ 1/3 cycles  │
│ • Grounded: ✓           │  │              │
│ • No hallucination: ✓   │  │ Status: OK  │
└──────────────────────────┘  └──────────────┘
```

### Status Display (Right Side)
Shows:
- System status (Ready/Initializing)
- Database statistics
- Last update time

---

## ❓ Example Queries

### Supported Query Types

#### 1. Constituency Name Queries
```
✓ "Who won in Kumarapalayam?"
✓ "Tell me about Avadi election results"
✓ "Who won the Madurai election?"
```

#### 2. With Typos (Supported!)
```
✓ "Who won in Kumarabalayam?" (should correct to Kumarapalayam)
✓ "Madavoyel results" (should correct to Maduravoyal)
✓ "Kunnam winner" (should correct to Kunnam)
```

#### 3. General Election Questions
```
✓ "What are the main polling methods?"
✓ "How many constituencies in Tamil Nadu?"
✓ "What electoral systems are used?"
```

---

## 🔧 Configuration & Ports

### Default Port: 7875
```bash
# To use a different port, set environment variable:
$env:GRADIO_SERVER_PORT=7876
python app_gradio.py
```

### Available Ports
| Port | Default | Service |
|------|---------|---------|
| 7875 | ✓ | Gradio Web UI |
| 7876 | | Alternate (if 7875 in use) |
| 8501 | | Streamlit (alternative UI) |
| 5000 | | Flask API (if implemented) |

---

## ⚠️ Troubleshooting

### Issue: "Unable to connect to the remote server"
**Cause**: Server not started or port incorrect
```powershell
# Solution 1: Start server
python app_gradio.py

# Solution 2: Check if running
netstat -ano | findstr :7875
```

### Issue: "ModuleNotFoundError: No module named 'gradio'"
**Cause**: Dependencies not installed
```bash
pip install -r requirements.txt
```

### Issue: "Port already in use"
**Cause**: Another application using port 7875
```powershell
# Kill the process
taskkill /F /IM python.exe

# Or use different port
$env:GRADIO_SERVER_PORT=7876
python app_gradio.py
```

### Issue: "GOOGLE_API_KEY not found"
**Cause**: Missing .env file configuration
```bash
# Create/update .env file
echo "GOOGLE_API_KEY=your_api_key_here" > .env
```

### Issue: "First answer takes 5+ seconds"
**Normal**: First request initializes embeddings
- Subsequent queries: 2-3 seconds
- Subsequent answers: 0.5-1 second

---

## 🎨 User Experience Tips

### Best Practices
1. **Initialize First**: Always click "Initialize Agent" before asking
2. **Spell Names**: Use proper spelling for best results
3. **Be Specific**: "Kumarapalayam winner" vs "Kumarapalayam"
4. **Read Feedback**: Check "Reflection Feedback" section
5. **Review Sources**: Click context chunks to verify accuracy

### Interface Features
- **Dark Mode**: Handled by browser
- **Responsive**: Works on desktop and tablet
- **Real-time**: Live updates as processing happens
- **Transparent**: See all reasoning and sources

---

## 📊 Response Interpretation

### Answer Quality Indicators

**Excellent** (Score ≥ 0.9)
```
✓ All 4 criteria met
✓ No iterations needed
✓ High confidence in answer
```

**Good** (Score 0.75-0.89)
```
✓ Most criteria met
✓ 1-2 refinement iterations
✓ Reliable answer
```

**Fair** (Score < 0.75)
```
⚠ Some criteria missing
⚠ Multiple iterations used
⚠ Answer may need verification
```

### Tool Calls Explanation
```
• search_db       = Hybrid search (semantic + keyword)
• fuzzy_match     = Typo correction applied
• refine          = Answer was refined in reflection
• fallback        = Fallback search triggered
```

---

## 📞 Support & Debugging

### Enable Debug Mode
Add to your query:
```
"Show me detailed analysis for Kumarapalayam"
```

### View Server Logs
PowerShell window shows:
- Query received
- Tools called
- Retrieval results
- Reflection scores
- Final answer

### Performance Metrics (Shown in logs)
- **Retrieval Time**: 200-300ms
- **Generate Time**: 1-2s
- **Reflection Time**: 0.5-1s
- **Total Time**: 2-5s

---

## 🎓 Learning Resources

### Documentation Files
- `COMPREHENSIVE_CODEBASE_ANALYSIS.md` - Full technical details
- `SYSTEM_ARCHITECTURE_ANALYSIS.md` - Data flow and algorithms
- `README.md` - Project overview
- `SETUP.md` - Detailed setup instructions

### Key Concepts
- **RAG**: Retrieval-Augmented Generation
- **LLM**: Large Language Model
- **Vector DB**: Semantic search database
- **Fuzzy Matching**: Typo correction

---

## 🚀 Advanced Usage

### Custom Questions
The system handles:
- **Natural language**: "Who won the election in X?"
- **Variations**: "X constituency results", "X election winner"
- **Typos**: Up to 1-2 character differences
- **Multi-word**: Long constituency names work fine

### API Access (If Needed)
```python
from pipeline.agent import ElectionAgent

agent = ElectionAgent()
result = agent.run("Who won in Kumarapalayam?")
print(result['final_answer'])
```

---

## ✅ Verification Checklist

Before using:
- [ ] Python 3.9+ installed
- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] `.env` file has `GOOGLE_API_KEY`
- [ ] Virtual environment activated
- [ ] Server started: `python app_gradio.py`
- [ ] Browser can access: `http://127.0.0.1:7875`
- [ ] First page loads (may take 2-3 seconds)

---

**Last Updated**: March 26, 2026  
**UI Framework**: Gradio 6.10.0  
**Server Port**: 7875 (configurable)
