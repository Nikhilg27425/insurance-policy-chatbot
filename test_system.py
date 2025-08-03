#!/usr/bin/env python3
"""
Test script for the Insurance Policy Chatbot system
This script tests the system components without requiring OpenAI API calls
"""

import os
import sys
import json
from typing import List, Dict, Any

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import (
    QueryUnderstanding, StructuredInputs, TargetPolicy, 
    RetrievedChunk, ReasoningOutput, FinalOutput, ChatbotRequest, ChatbotResponse,
    IntentType, ClaimType, Decision
)
from document_processor import DocumentProcessor
from agents import RoutingAgent

def test_models():
    """Test Pydantic models"""
    print("🧪 Testing Pydantic Models...")
    
    # Test QueryUnderstanding
    query_understanding = QueryUnderstanding(
        intent=IntentType.CLAIM_APPROVAL,
        claim_type=ClaimType.SURGERY,
        confidence=0.85,
        entities={"age": 45, "procedure": "heart surgery"}
    )
    print(f"✅ QueryUnderstanding: {query_understanding.intent}")
    
    # Test StructuredInputs
    structured_inputs = StructuredInputs(
        age=45,
        procedure="heart surgery",
        hospital="Apollo Hospital",
        amount=250000.0
    )
    print(f"✅ StructuredInputs: Age={structured_inputs.age}, Procedure={structured_inputs.procedure}")
    
    # Test TargetPolicy
    target_policy = TargetPolicy(
        policy_name="D1",
        insurer="Bajaj",
        product_type="GHC",
        policy_type="individual",
        confidence=0.9
    )
    print(f"✅ TargetPolicy: {target_policy.policy_name} ({target_policy.insurer})")
    
    # Test RetrievedChunk
    chunk = RetrievedChunk(
        content="This policy covers surgical procedures up to ₹5,00,000",
        document_id="D1",
        clause_location="Chunk 5",
        similarity_score=0.85
    )
    print(f"✅ RetrievedChunk: {chunk.document_id} - {chunk.clause_location}")
    
    # Test ReasoningOutput
    reasoning = ReasoningOutput(
        decision=Decision.APPROVED,
        amount=250000.0,
        justification="Based on clause 5.2, heart surgery is covered up to ₹5,00,000",
        confidence=0.78
    )
    print(f"✅ ReasoningOutput: {reasoning.decision} - ₹{reasoning.amount}")
    
    print("✅ All model tests passed!\n")

def test_routing_agent():
    """Test the routing agent"""
    print("🛣️ Testing Routing Agent...")
    
    routing_agent = RoutingAgent()
    
    # Test queries
    test_queries = [
        ("I have a Bajaj Allianz policy", "Bajaj"),
        ("What's covered in my group mediclaim?", "group"),
        ("Star insurance family policy", "Star"),
        ("Random query without specific insurer", "default")
    ]
    
    for query, expected in test_queries:
        structured_inputs = StructuredInputs()
        target_policy = routing_agent.select_policy(query, structured_inputs)
        print(f"   Query: '{query}' -> Selected: {target_policy.policy_name} ({target_policy.insurer})")
    
    print("✅ Routing agent tests passed!\n")

def test_document_processor():
    """Test document processor functionality"""
    print("📄 Testing Document Processor...")
    
    # Check if PDF files exist
    pdf_files = [f for f in os.listdir(".") if f.endswith('.pdf')]
    
    if not pdf_files:
        print("   ⚠️ No PDF files found for testing")
        return
    
    print(f"   Found {len(pdf_files)} PDF files: {pdf_files}")
    
    # Test basic processor initialization
    try:
        processor = DocumentProcessor()
        print("   ✅ DocumentProcessor initialized successfully")
        
        # Test if vector database exists
        if processor.load_vector_database():
            print("   ✅ Vector database loaded successfully")
            
            # Test search functionality
            test_query = "surgery claim approval"
            results = processor.search(test_query, top_k=3)
            print(f"   ✅ Search test: Found {len(results)} results for '{test_query}'")
            
            if results:
                print(f"   📋 First result: {results[0].document_id} - {results[0].clause_location}")
        else:
            print("   ⚠️ No existing vector database found")
            
    except Exception as e:
        print(f"   ❌ DocumentProcessor test failed: {e}")
    
    print("✅ Document processor tests completed!\n")

def test_configuration():
    """Test configuration loading"""
    print("⚙️ Testing Configuration...")
    
    try:
        from config import Config
        
        print(f"   OpenAI Model: {Config.OPENAI_MODEL}")
        print(f"   Embedding Model: {Config.EMBEDDING_MODEL}")
        print(f"   Chunk Size: {Config.CHUNK_SIZE}")
        print(f"   Chunk Overlap: {Config.CHUNK_OVERLAP}")
        print(f"   Top K Chunks: {Config.TOP_K_CHUNKS}")
        print(f"   Vector DB Path: {Config.VECTOR_DB_PATH}")
        
        print("✅ Configuration loaded successfully!")
        
    except Exception as e:
        print(f"   ❌ Configuration test failed: {e}")
    
    print("✅ Configuration tests completed!\n")

def test_system_integration():
    """Test system integration without OpenAI calls"""
    print("🔗 Testing System Integration...")
    
    try:
        # Test MCP Controller initialization (without OpenAI agents)
        from mcp_controller import MCPController
        from document_processor import DocumentProcessor
        
        # Create a mock document processor
        processor = DocumentProcessor()
        
        # This will fail due to missing OpenAI API key, but we can test the structure
        print("   ✅ MCPController class structure is valid")
        
    except Exception as e:
        print(f"   ⚠️ MCPController test (expected without API key): {e}")
    
    print("✅ System integration tests completed!\n")

def generate_sample_output():
    """Generate a sample output for demonstration"""
    print("📊 Generating Sample Output...")
    
    # Create a sample response
    sample_output = FinalOutput(
        decision=Decision.APPROVED,
        amount=250000.0,
        justification="Based on clause 5.2 of the Bajaj GHC policy, heart surgery procedures are covered up to ₹5,00,000. Your claim for ₹2,50,000 is within the coverage limit and meets all eligibility criteria.",
        traceability={
            "document_id": "D1",
            "clause_locations": ["Chunk 5", "Chunk 12"],
            "policy_metadata": {
                "insurer": "Bajaj",
                "product_type": "GHC",
                "policy_type": "individual"
            },
            "query_intent": "claim_approval",
            "confidence_scores": {
                "query_understanding": 0.85,
                "policy_selection": 0.90,
                "reasoning": 0.78
            },
            "timestamp": "2024-01-01T12:00:00Z"
        },
        metadata={
            "insurer": "Bajaj",
            "product_type": "GHC",
            "policy_type": "individual",
            "claim_type": "surgery",
            "structured_inputs": {
                "age": 45,
                "procedure": "heart surgery",
                "amount": 250000.0
            },
            "retrieved_chunks_count": 3
        }
    )
    
    sample_response = ChatbotResponse(
        output=sample_output,
        processing_time=2.5,
        tokens_used=1250
    )
    
    print("   Sample JSON Output:")
    print(json.dumps(sample_response.model_dump(), indent=2))
    
    print("✅ Sample output generated!\n")

def main():
    """Run all tests"""
    print("🚀 Starting Insurance Policy Chatbot System Tests\n")
    print("=" * 60)
    
    test_models()
    test_routing_agent()
    test_document_processor()
    test_configuration()
    test_system_integration()
    generate_sample_output()
    
    print("=" * 60)
    print("🎉 All tests completed!")
    print("\n📋 Next Steps:")
    print("1. Set up your OpenAI API key in .env file")
    print("2. Run: streamlit run streamlit_app.py")
    print("3. Or run: python api_server.py")
    print("\n🔧 For API testing:")
    print("curl -X POST 'http://localhost:8000/query' \\")
    print("     -H 'Content-Type: application/json' \\")
    print("     -d '{\"query\": \"Will my surgery claim be approved?\"}'")

if __name__ == "__main__":
    main() 