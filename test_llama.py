"""
Quick test script to verify Llama/Ollama connection
"""

import os
from dotenv import load_dotenv
from langchain_ollama import ChatOllama

# Load environment variables
load_dotenv()

# Test connection
print("🔍 Testing Ollama/Llama connection...")
print(f"📍 Base URL: {os.getenv('OLLAMA_BASE_URL')}")
print(f"🦙 Model: {os.getenv('OLLAMA_MODEL')}")

try:
    llm = ChatOllama(
        model=os.getenv("OLLAMA_MODEL", "llama2"),
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        temperature=0.7
    )
    
    print("\n🚀 Sending test prompt...")
    response = llm.invoke("Hello! Can you briefly introduce yourself in one sentence?")
    
    print("\n✅ SUCCESS! Llama is working!")
    print(f"\n🦙 Response: {response.content}")
    print("\n" + "="*60)
    
    # Test with resume analysis prompt
    print("\n🧪 Testing resume analysis capability...")
    test_prompt = """
    Analyze this resume snippet:
    
    "Python Developer with 5 years of experience in Django, Flask, and FastAPI. 
    Strong skills in PostgreSQL, Docker, and AWS."
    
    Extract the key skills in a comma-separated list.
    """
    
    response2 = llm.invoke(test_prompt)
    print(f"\n🦙 Skills Extraction: {response2.content}")
    print("\n✅ Resume analysis test passed!")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    print("\n💡 Make sure Ollama is running: ollama serve")
    print("💡 Or pull the model: ollama pull llama2")
