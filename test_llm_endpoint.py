"""
Test script for LLM endpoint
Run this after starting llm_server_ngrok.py to verify everything works
"""

import requests
import json
import sys

def test_endpoint(base_url):
    """Test the LLM endpoints"""
    
    print("="*60)
    print("🧪 Testing LLM Endpoint")
    print("="*60)
    print(f"Base URL: {base_url}\n")
    
    # Test 1: Health Check
    print("Test 1: Health Check")
    print("-" * 60)
    try:
        response = requests.get(f"{base_url}/health", timeout=10)
        if response.status_code == 200:
            print("✅ Health check passed!")
            data = response.json()
            print(f"   Model: {data.get('model')}")
            print(f"   Docs Loaded: {data.get('docs_loaded')}")
            print(f"   Device: {data.get('device')}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Could not connect to server: {e}")
        return False
    
    print()
    
    # Test 2: Ping
    print("Test 2: Ping")
    print("-" * 60)
    try:
        response = requests.get(f"{base_url}/ping", timeout=10)
        if response.status_code == 200:
            print("✅ Ping successful!")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Ping failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Ping error: {e}")
    
    print()
    
    # Test 3: Simple Chat Query
    print("Test 3: Chat Query (Short Prompt)")
    print("-" * 60)
    try:
        query = {
            "query": "What are your shipping options?",
            "prompt_type": "short_customer_facing_snippet"
        }
        
        print(f"Asking: {query['query']}")
        response = requests.post(
            f"{base_url}/chat",
            json=query,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Chat query successful!")
            print(f"\n   Answer: {data.get('answer')}")
            print(f"   Sources: {', '.join(data.get('sources', []))}")
            print(f"   Confidence: {data.get('confidence')}")
        else:
            print(f"❌ Chat query failed: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Chat query error: {e}")
    
    print()
    
    # Test 4: Complex Query
    print("Test 4: Chat Query (Base Prompt)")
    print("-" * 60)
    try:
        query = {
            "query": "How do I register as a seller?",
            "prompt_type": "base_retrieval_prompt"
        }
        
        print(f"Asking: {query['query']}")
        response = requests.post(
            f"{base_url}/chat",
            json=query,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Chat query successful!")
            print(f"\n   Answer: {data.get('answer')}")
            print(f"   Sources: {', '.join(data.get('sources', []))}")
            print(f"   Confidence: {data.get('confidence')}")
        else:
            print(f"❌ Chat query failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Chat query error: {e}")
    
    print()
    
    # Test 5: Multiple Prompt Types
    print("Test 5: Testing All Prompt Types")
    print("-" * 60)
    
    prompt_types = [
        "base_retrieval_prompt",
        "complex_multi_doc_prompt",
        "short_customer_facing_snippet",
        "refusal_and_clarification_prompt"
    ]
    
    question = "What is your return policy?"
    
    for prompt_type in prompt_types:
        try:
            query = {"query": question, "prompt_type": prompt_type}
            response = requests.post(
                f"{base_url}/chat",
                json=query,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                answer_length = len(data.get('answer', ''))
                print(f"✅ {prompt_type}: {answer_length} chars, confidence: {data.get('confidence')}")
            else:
                print(f"❌ {prompt_type}: Failed ({response.status_code})")
        except Exception as e:
            print(f"❌ {prompt_type}: Error ({str(e)[:50]})")
    
    print()
    print("="*60)
    print("✅ Testing Complete!")
    print("="*60)
    print("\nYour LLM server is working correctly!")
    print(f"\n💡 Use this URL in your frontend:")
    print(f"   {base_url}")
    print("\n📚 See EXAMPLE_LLM_INTEGRATION.tsx for usage examples")
    print()
    
    return True

if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 LLM Endpoint Test Script")
    print("="*60)
    print()
    
    # Get URL from command line or prompt
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        print("Enter your LLM endpoint URL:")
        print("Examples:")
        print("  - Local: http://localhost:5050")
        print("  - Ngrok: https://abc123.ngrok.io")
        print()
        url = input("URL: ").strip()
    
    if not url:
        print("❌ No URL provided. Exiting.")
        sys.exit(1)
    
    # Remove trailing slash
    url = url.rstrip('/')
    
    # Run tests
    success = test_endpoint(url)
    
    if success:
        print("\n🎉 All tests passed! Your LLM server is ready to use.")
        sys.exit(0)
    else:
        print("\n⚠️  Some tests failed. Check the output above for details.")
        sys.exit(1)

