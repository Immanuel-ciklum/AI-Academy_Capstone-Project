#!/usr/bin/env python3
"""Minimal test - just try to call the LLM."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

# Check what's loaded
import os
from dotenv import load_dotenv
load_dotenv(override=True)

api_key = os.getenv("GOOGLE_API_KEY", "").strip()
print(f"API Key loaded: {api_key[:20]}..." if api_key else "NO API KEY")
print(f"Length: {len(api_key)}")

# Try using the LLM
try:
    from langchain_google_genai import ChatGoogleGenerativeAI
    
    print("\nInitializing LLM...")
    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash",
        api_key=api_key,
        temperature=0.2
    )
    
    print("LLM initialized. Invoking...")
    response = llm.invoke("Say OK")
    print(f"✅ SUCCESS: {response.content}")
    
except Exception as e:
    print(f"❌ ERROR: {e}")
    
    # Print more details
    import traceback
    print("\nFull traceback:")
    traceback.print_exc()
