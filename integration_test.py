#!/usr/bin/env python3
"""
Integration test that saves diagnostic output to JSON for inspection.
"""
import sys
import json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from pipeline.agent import ElectionAgent
from pipeline.rag_tools import RAGTools

results = {
    "test": "Direct integration test",
    "question": "Who won in Kumarabalayam?",
    "steps": []
}

try:
    # Step 1: Initialize
    results["steps"].append({"step": "Initialize", "status": "in_progress"})
    agent = ElectionAgent()
    rag = RAGTools()
    results["steps"][-1]["status"] = "success"
    
    # Step 2: Extract location
    results["steps"].append({"step": "Extract location", "status": "in_progress"})
    question = "Who won in Kumarabalayam?"
    location = agent._extract_location(question)
    results["steps"][-1].update({
        "status": "success",
        "extracted_location": location,
        "location_empty": not location
    })
    
    # Step 3: Fuzzy match
    results["steps"].append({"step": "Fuzzy match", "status": "in_progress"})
    if location:
        best_match, confidence = agent._get_best_constituency_match(location.lower())
        results["steps"][-1].update({
            "status": "success",
            "input": location.lower(),
            "best_match": best_match,
            "confidence": confidence
        })
    else:
        results["steps"][-1]["status"] = "skipped (no location)"
    
    # Step 4: Search database
    results["steps"].append({"step": "Search database", "status": "in_progress"})
    chunks = rag.search_election_db(question)
    results["steps"][-1].update({
        "status": "success",
        "chunks_count": len(chunks),
        "chunks_info": []
    })
    
    for i, chunk in enumerate(chunks[:3]):  # First 3 chunks
        chunk_info = {
            "index": i,
            "has_content": hasattr(chunk, 'content'),
            "has_page_content": hasattr(chunk, 'page_content'),
            "content_length": 0,
            "content_preview": ""
        }
        if hasattr(chunk, 'content'):
            content = chunk.content
            chunk_info["content_length"] = len(content)
            chunk_info["content_preview"] = content[:200]
        elif hasattr(chunk, 'page_content'):
            content = chunk.page_content
            chunk_info["content_length"] = len(content)
            chunk_info["content_preview"] = content[:200]
        results["steps"][-1]["chunks_info"].append(chunk_info)
    
    # Step 5: Build answer
    results["steps"].append({"step": "Build factual answer", "status": "in_progress"})
    answer = agent._build_factual_answer_from_chunks(question, chunks)
    results["steps"][-1].update({
        "status": "success",
        "answer_length": len(answer),
        "answer_empty": not answer,
        "answer_preview": answer[:200] if answer else ""
    })
    
    # Step 6: Summary
    results["steps"].append({
        "step": "Summary",
        "status": "success",
        "success": bool(answer),
        "message": "Answer building succeeded!" if answer else "Answer building returned empty"
    })
    
except Exception as e:
    import traceback
    results["steps"][-1]["status"] = "error"
    results["error"] = str(e)
    results["traceback"] = traceback.format_exc()

# Write results to JSON
output_file = "integration_test_output.json"
with open(output_file, 'w') as f:
    json.dump(results, f, indent=2, default=str)

print(f"Test results written to {output_file}")
print(json.dumps(results, indent=2, default=str))
