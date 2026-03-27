#!/usr/bin/env python3
"""
Detailed diagnostic for API key validation.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import os
from dotenv import load_dotenv

# Force reload
load_dotenv(override=True)

api_key = os.getenv("GOOGLE_API_KEY", "").strip()

print("=" * 80)
print("DETAILED API KEY DIAGNOSTIC")
print("=" * 80)

print(f"\n1. API Key Details:")
print(f"   Raw key: {api_key}")
print(f"   Length: {len(api_key)}")
print(f"   Starts with 'AIza': {api_key.startswith('AIza')}")
print(f"   Has spaces: {' ' in api_key}")
print(f"   Full repr: {repr(api_key)}")

print(f"\n2. Testing with Google's REST API directly...")

import requests
import json

# Test with Google's REST API
test_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"

test_payload = {
    "contents": [{
        "parts": [{"text": "Say OK"}]
    }]
}

headers = {
    "Content-Type": "application/json"
}

params = {
    "key": api_key
}

try:
    print(f"   Making request to: {test_url}")
    print(f"   With API key: {api_key[:30]}...")
    
    response = requests.post(
        test_url,
        json=test_payload,
        headers=headers,
        params=params,
        timeout=10
    )
    
    print(f"   Response status: {response.status_code}")
    
    if response.status_code == 200:
        print(f"   ✅ API KEY IS VALID!")
        print(f"   Response: {response.json()}")
    else:
        print(f"   ❌ Error response:")
        try:
            error_data = response.json()
            print(f"   {json.dumps(error_data, indent=2)}")
        except:
            print(f"   Raw response: {response.text[:500]}")
            
except Exception as e:
    print(f"   ❌ Connection error: {str(e)}")

print("\n" + "=" * 80)
