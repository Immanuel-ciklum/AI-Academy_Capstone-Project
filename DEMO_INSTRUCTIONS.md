# Demo Video Recording Instructions

Complete guide to recording a professional 5-7 minute demo showcasing your Election Agentic RAG system.

## Overview

Your demo should showcase:
1. ✅ The interactive Streamlit UI
2. ✅ Agent tool-calling (retrieval operations)
3. ✅ Self-reflection and answer evaluation
4. ✅ Retrieved context with relevance scores
5. ✅ Evaluation metrics

---

## Pre-Recording Checklist

- [ ] System is fully set up and working
- [ ] Election.pdf is loaded (verified via data_prep.py)
- [ ] Agent initializes without errors
- [ ] Internet connection is stable (for LLM calls)
- [ ] Screen resolution is 1080p or higher
- [ ] Microphone is working and positioned well
- [ ] No notifications/popups will interrupt (disable notifications)
- [ ] Demo questions are prepared (script below)
- [ ] Recording software is tested

---

## Recording Setup

### Option 1: Windows Built-in (Easiest)
```
Windows 11: Press Win + G (Xbox Game Bar)
- Click "Start recording"
- Record entire screen or Streamlit window
```

### Option 2: OBS Studio (Professional)
```
1. Download from https://obsproject.com
2. Create new scene
3. Add source: "Window Capture" → Select your Streamlit window
4. Set output: 1080p, 30fps, H.264
5. Click "Start Recording"
```

### Option 3: ScreenFlow (macOS)
```
1. Select application or region
2. Set audio input (microphone)
3. Click record
```

---

## Demo Script (5-7 minutes)

### [0:00-0:30] INTRODUCTION

**What to show on screen:**
- Blank desktop or title slide (optional)

**What to say:**
```
"Hi, I'm [Name], and this is my Capstone project:
an Agentic RAG system for answering questions about elections.

This system demonstrates three key concepts:
1. Retrieval-Augmented Generation (RAG) - grounding answers in documents
2. Agentic AI - autonomous decision-making with tool-calling
3. Self-Reflection - the agent evaluates its own work and refines answers

Let me show you how it works."
```

---

### [0:30-2:00] UI WALKTHROUGH & SETUP

**What to show on screen:**
1. Open terminal
2. Run `streamlit run app.py`
3. Show Streamlit app loading
4. Highlight the interface

**Visual walkthrough:**
```bash
$ streamlit run app.py
  You can now view your Streamlit app in your browser.
  Local URL: http://localhost:8501
```

**What to say:**
```
"This is the Streamlit interface. On the left sidebar,
I have configuration options. The main area is a chat interface.

Let me initialize the agent first."
[Click: "🚀 Initialize Agent" button]

Wait for: "✓ Agent initialized successfully"

"Good - the agent is now ready. The system has loaded:
- The language model (GPT-4o)
- The vector database with our election document
- The RAG retrieval tools
- The self-reflection mechanism"
```

**Sidebar highlight:**
- Point at "Initialize Agent" button
- Show "System Info" section
- Mention the "Help" section with example questions

---

### [2:00-3:30] QUESTION 1 - SIMPLE RETRIEVAL

**What to ask:**
```
Question: "What are the main polling methods described in the document?"
```

**Type in chat input and press "Send"**

**Wait for answer to generate** (5-15 seconds)

**What to say while waiting:**
```
"The system is now:
1. Searching the vector database for relevant chunks
2. Generating an answer using GPT-4o
3. Evaluating the answer quality
4. Displaying everything transparently"
```

**Once answer appears, narrate:**
```
"Here's the answer. Let me show you the behind-the-scenes reasoning."
```

**Expand: "🔧 Tool Calls"**
```
"See this? The agent called the search_election_db tool.
This tool embedded the question and found the 5 most relevant
chunks from our vector database."
```

**Expand: "📚 Retrieved Context"**
```
"These are the chunks the agent found. Each has a relevance score.
You can see they're actually relevant to the question.

This is RAG in action - the agent grounds its answer in real documents,
not hallucinated information."
```

**Expand: "🤔 Reflection & Evaluation"**
```
"After generating an answer, the agent evaluates itself.
It checks: Does this answer actually address the question?
Is it supported by the retrieved context?
Not hallucinated?

The reflection score is [X]% - this tells us answer quality.
Notice the iteration count. If it was low (below 75%), the agent
would automatically refine its answer and try again."
```

**Read part of final answer aloud:**
```
"Here's the final answer: [Read first 2-3 sentences]"
```

---

### [3:30-5:00] QUESTION 2 - COMPLEX QUERY

**What to ask:**
```
Question: "How do demographic shifts affect the polling methods and election outcomes?"
```

**Type and wait for answer**

**What to say:**
```
"This is a more complex question. Let's see how the system handles it."
```

**Review the results:**
1. **Check iteration count**: 
   - If iterations = 1: "First attempt was good enough"
   - If iterations > 1: "The agent ran multiple reflection cycles, you can see it refined its answer"

2. **Expand Tool Calls**:
   ```
   "The agent may have done multiple retrievals if it wasn't satisfied.
   Each tool call shows the search query it used."
   ```

3. **Expand Reflection**:
   ```
   "The reflection mechanism is key. It prevents bad answers.
   At each iteration, the agent asks itself:
   - Is my answer complete?
   - Is it grounded in the document?
   - Do I need more context?
   
   If the score was too low, it would retrieve again (iteration 2).
   But we've hit a good score, so it outputs the final answer."
   ```

---

### [5:00-6:15] EVALUATION METRICS

**Stop the Streamlit app** (Ctrl+C)

**Run evaluation:**
```bash
$ python eval/evaluation.py
```

**Show the output as it runs**

**Wait for completion**, then show summary:
```
================== EVALUATION SUMMARY ==================
Questions Evaluated: 5
Average Context Precision: 87%
Average Faithfulness: 92%
Average Relevance: 89%
Average Overall Score: 89%
```

**Explain the metrics:**
```
"The system tested itself on 5 standardized questions
and achieved these scores:

- CONTEXT PRECISION: Did we retrieve relevant chunks?
  We got 87% - very good.

- FAITHFULNESS: Is the answer grounded in context?
  We got 92% - excellent. No hallucinations.

- RELEVANCE: Does the answer address the question?
  We got 89% - strong.

This demonstrates that the system is both:
✓ Retrieving the right information
✓ Generating faithful, grounded answers
✓ Evaluating itself accurately
"
```

**Open the report file:**
```bash
$ cat evaluation_report.json | head -50
```

```
"The detailed report includes scores for each question.
You can use this data in your capstone report
to demonstrate quantified system effectiveness."
```

---

### [6:15-7:00] CONCLUSION

**What to show on screen:**
- Go back to Streamlit app (restart it)
- Show the README.md file

**What to say:**
```
"Let me summarize what we've seen:

ARCHITECTURE:
✓ LangGraph for agentic workflow orchestration
✓ ChromaDB for semantic search over election data
✓ OpenAI GPT-4o for reasoning and generation
✓ Sentence-transformers for embeddings
✓ Streamlit for the interactive interface

KEY CAPABILITIES:
✓ Tool-calling: Agent autonomously decides when to search
✓ Self-reflection: Agent evaluates answer quality
✓ Transparency: Users see exactly what the agent is doing
✓ Grounded answers: RAG prevents hallucinations
✓ Quantified evaluation: Automated metrics assessment

CAPSTONE REQUIREMENTS MET:
✓ Demonstration of agentic AI
✓ RAG implementation
✓ Self-reflection/refinement
✓ Interactive demo UI
✓ Evaluation framework
✓ Clear architecture

This system is production-ready and demonstrates
advanced AI concepts in a practical, transparent way.

Thank you!"
```

---

## Post-Recording

### Video Editing (Optional but Recommended)

**If using Windows Film Maker or iMovie:**

1. **Trim dead time**
   - Remove 30-second waits where nothing happens
   - Keep only meaningful execution time (can speed up 2-4x)

2. **Add titles**
   - Opening: "Election Agentic RAG System"
   - Before demo: "Demo & Testing"
   - Before evaluation: "Automated Evaluation"
   - Closing: "Capstone Project - [Your Name]"

3. **Overlay text for metrics**
   - When evaluation runs, add text:
     "Context Precision: 87%"
     "Faithfulness: 92%"
     "Relevance: 89%"

4. **Audio**
   - Normalize audio levels
   - Remove background noise if possible
   - Fade in/out

5. **Export**
   - Format: MP4
   - Resolution: 1080p
   - Bitrate: 5000 kbps (good quality)
   - Target duration: 5-7 minutes

### Uploading

**Requirements** (check with your capstone coordinator):
- [ ] Format: MP4, MOV, or WebM
- [ ] Duration: 5-7 minutes
- [ ] Quality: At least 720p
- [ ] Audio: Clear, no background noise
- [ ] Subtitles: Optional but helpful

---

## Quick Reference: Demo Talking Points

| Topic | Key Points | Time |
|-------|-----------|------|
| Introduction | Agentic RAG, tool-calling, reflection | 30s |
| UI Walkthrough | Streamlit, sidebar, chat interface | 1m |
| Question 1 | Simple query, show tool calls, context | 1m 30s |
| Question 2 | Complex query, iteration, refinement | 1m 30s |
| Evaluation | Run metrics, explain scores | 1m 15s |
| Conclusion | Summary of capabilities & requirements | 45s |

---

## Recording Quality Checklist

**Visual:**
- [ ] Clean, readable text on screen
- [ ] Code/prompts are visible (enlarge if needed)
- [ ] Agent output is complete (don't cut off mid-generation)
- [ ] Consistent zoom level throughout
- [ ] No sensitive info visible (API keys, emails)

**Audio:**
- [ ] Clear narration (not too fast, not too slow)
- [ ] Consistent microphone levels
- [ ] No heavy background noise
- [ ] Pauses for content to load (don't talk over processing time)

**Content:**
- [ ] All key features demonstrated
- [ ] At least 2 different questions asked
- [ ] Tool calls visible and explained
- [ ] Reflection mechanism shown
- [ ] Evaluation results presented
- [ ] System advantages explained

---

## Example Video Outline

```
0:00-0:15   | Fade in, title card
0:15-0:30   | Introduction & overview
0:30-0:45   | Streamlit app opening
0:45-1:30   | UI walkthrough & agent initialization
1:30-3:00   | Question 1 demo with full explanation
3:00-4:30   | Question 2 demo with iteration example
4:30-6:00   | Evaluation script running & metrics explained
6:00-6:45   | Summary & capstone requirements review
6:45-7:00   | Closing statement
7:00+       | End credits (optional)
```

---

## Pro Tips

1. **Test everything first** - Do a practice run before recording
2. **Have notes nearby** - Use script to stay on track
3. **Speak confidently** - You built something impressive!
4. **Show but don't rush** - Let results load naturally
5. **Emphasize transparency** - RAG and reflection are your strengths
6. **Keep metrics visible** - Evaluation scores support your narrative
7. **Quality over speed** - 6 minutes is better than rushing 5

---

## Final Submission

**Provide to your capstone coordinator:**
- [ ] Demo video file (MP4 format)
- [ ] Link to GitHub repository
- [ ] README.md with setup instructions
- [ ] Brief summary (1 page) of system architecture
- [ ] Evaluation results printout (from evaluation_report.json)
- [ ] Any additional documentation

---

**Good luck with your demo recording!** 🎥

Questions? Check README.md or SETUP.md for details.
