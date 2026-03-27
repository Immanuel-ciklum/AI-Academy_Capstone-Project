#!/usr/bin/env python3
"""Quick test of answer building with actual data."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from pipeline.agent import ElectionAgent
from pipeline.rag_tools import RAGTools

# Test with actual query
question = "Who won in Kumarabalayam?"

output_lines = []
output_lines.append("=" * 80)
output_lines.append("QUICK TEST: Answer Building")
output_lines.append("=" * 80)

try:
    agent = ElectionAgent()
    rag_tools = RAGTools()
    
    output_lines.append(f"\n1. Testing location extraction from: {question}")
    location = agent._extract_location(question)
    output_lines.append(f"   Extracted location: '{location}'")

    output_lines.append(f"\n2. Testing fuzzy matching for '{location}'")
    best_match, confidence = agent._get_best_constituency_match(location.lower())
    output_lines.append(f"   Best match: '{best_match}' (confidence: {confidence:.2%})")

    output_lines.append(f"\n3. Retrieving chunks from ChromaDB...")
    # Use RAGTools to search
    if rag_tools.collection:
        # Do a semantic search
        results = rag_tools.collection.query(
            query_texts=[question],
            n_results=15,
            include=["documents", "metadatas", "distances"]
        )
        
        # Convert to document objects
        chunks = []
        if results and results.get("documents"):
            for doc_ids, distances in zip(results["documents"][0], results.get("distances", [[]])[0]):
                class SimpleChunk:
                    def __init__(self, content):
                        self.page_content = content
                        self.content = content
                chunks.append(SimpleChunk(doc_ids))
        
        output_lines.append(f"   Retrieved {len(chunks)} chunks")

        # Merge chunks
        merged_text = "\n".join([chunk.page_content for chunk in chunks])
        output_lines.append(f"   Merged context length: {len(merged_text)} characters")

        # Show first chunk
        if chunks:
            output_lines.append(f"\n4. First chunk (first 300 chars):")
            output_lines.append(f"   {chunks[0].page_content[:300]}")

        # Show chunk preview
        output_lines.append(f"\n5. Looking for rank 1 and rank 2 rows in chunks...")
        lines = merged_text.split('\n')
        output_lines.append(f"   Total lines: {len(lines)}")

        rank_1_found = False
        rank_2_found = False

        for line in lines:
            line_stripped = line.strip()
            if not line_stripped:
                continue
            if line_stripped.startswith('1 ') or (line_stripped[0:1] == '1' and len(line_stripped) > 1 and line_stripped[1] in ' \t.'):
                output_lines.append(f"   FOUND RANK 1: {line_stripped[:80]}")
                rank_1_found = True
                break

        for line in lines:
            line_stripped = line.strip()
            if not line_stripped:
                continue
            if line_stripped.startswith('2 ') or (line_stripped[0:1] == '2' and len(line_stripped) > 1 and line_stripped[1] in ' \t.'):
                output_lines.append(f"   FOUND RANK 2: {line_stripped[:80]}")
                rank_2_found = True
                break

        if not rank_1_found:
            output_lines.append(f"   NO RANK 1 FOUND in chunks")
        if not rank_2_found:
            output_lines.append(f"   NO RANK 2 FOUND in chunks")

        output_lines.append(f"\n6. Testing answer building...")
        answer = agent._build_factual_answer_from_chunks(question, chunks)
        output_lines.append(f"   Result length: {len(answer)} characters")
        if answer:
            output_lines.append(f"   ANSWER RETURNED: {answer[:200]}")
        else:
            output_lines.append(f"   ANSWER IS EMPTY - This is why LLM fallback happens!")
    else:
        output_lines.append("   ERROR: Could not connect to ChromaDB")

except Exception as e:
    output_lines.append(f"\nERROR: {e}")
    import traceback
    output_lines.append(traceback.format_exc())

output_lines.append("\n" + "=" * 80)

# Write to file
with open('test_output.txt', 'w') as f:
    f.write('\n'.join(output_lines))

# Also print to stdout
print('\n'.join(output_lines))
