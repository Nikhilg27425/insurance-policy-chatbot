#!/usr/bin/env python3
"""
Demo script for the Insurance Policy Chatbot
This script demonstrates the system architecture and flow
"""

import os
import sys
import json
from datetime import datetime

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from models import (
    QueryUnderstanding, StructuredInputs, TargetPolicy, 
    RetrievedChunk, ReasoningOutput, FinalOutput, ChatbotRequest, ChatbotResponse,
    IntentType, ClaimType, Decision
)
from document_processor import DocumentProcessor
from agents import RoutingAgent

def demo_system_flow():
    """Demonstrate the complete system flow"""
    print("🏥 Insurance Policy Chatbot - System Demo")
    print("=" * 60)
    
    # Sample query
    query = "Will my heart surgery claim be approved? I'm 45 years old and the procedure costs ₹2,50,000"
    print(f"📝 Sample Query: {query}")
    print()
    
    # Step 1: Query Understanding (Mock)
    print("🔍 Step 1: Query Understanding")
    query_understanding = QueryUnderstanding(
        intent=IntentType.CLAIM_APPROVAL,
        claim_type=ClaimType.SURGERY,
        confidence=0.85,
        entities={"age": 45, "procedure": "heart surgery", "amount": 250000}
    )
    print(f"   Intent: {query_understanding.intent.value}")
    print(f"   Claim Type: {query_understanding.claim_type.value}")
    print(f"   Confidence: {query_understanding.confidence}")
    print()
    
    # Step 2: Parsing (Mock)
    print("📝 Step 2: Parsing Query")
    structured_inputs = StructuredInputs(
        age=45,
        procedure="heart surgery",
        hospital="Apollo Hospital",
        amount=250000.0,
        diagnosis="Coronary artery disease"
    )
    print(f"   Age: {structured_inputs.age}")
    print(f"   Procedure: {structured_inputs.procedure}")
    print(f"   Hospital: {structured_inputs.hospital}")
    print(f"   Amount: ₹{structured_inputs.amount:,.2f}")
    print()
    
    # Step 3: Routing (Real)
    print("🛣️ Step 3: Policy Selection")
    routing_agent = RoutingAgent()
    target_policy = routing_agent.select_policy(query, structured_inputs)
    print(f"   Selected Policy: {target_policy.policy_name}")
    print(f"   Insurer: {target_policy.insurer}")
    print(f"   Product Type: {target_policy.product_type}")
    print(f"   Policy Type: {target_policy.policy_type}")
    print()
    
    # Step 4: Retrieval (Mock)
    print("🔍 Step 4: Retrieving Relevant Clauses")
    retrieved_chunks = [
        RetrievedChunk(
            content="Surgical procedures including heart surgery are covered up to ₹5,00,000 under this policy. Pre-authorization is required for procedures costing more than ₹1,00,000.",
            document_id="D1",
            clause_location="Chunk 5",
            similarity_score=0.92
        ),
        RetrievedChunk(
            content="The policy covers hospitalization expenses, surgeon fees, and post-operative care for approved surgical procedures. Age restrictions apply for certain procedures.",
            document_id="D1",
            clause_location="Chunk 12",
            similarity_score=0.85
        ),
        RetrievedChunk(
            content="Claims must be submitted within 30 days of discharge. Required documents include hospital bills, discharge summary, and pre-authorization approval.",
            document_id="D1",
            clause_location="Chunk 8",
            similarity_score=0.78
        )
    ]
    
    for i, chunk in enumerate(retrieved_chunks, 1):
        print(f"   Chunk {i}: {chunk.document_id} - {chunk.clause_location}")
        print(f"      Content: {chunk.content[:100]}...")
        print(f"      Similarity: {chunk.similarity_score:.2f}")
    print()
    
    # Step 5: Reasoning (Mock)
    print("🧠 Step 5: Generating Decision")
    reasoning_output = ReasoningOutput(
        decision=Decision.APPROVED,
        amount=250000.0,
        justification="Based on clause 5.2 of the Bajaj GHC policy, heart surgery procedures are covered up to ₹5,00,000. Your claim for ₹2,50,000 is within the coverage limit. The procedure is medically necessary and meets all eligibility criteria. Pre-authorization is recommended for smooth processing.",
        clause_references=["Clause 5.2 - Surgical Coverage", "Clause 8.1 - Pre-authorization Requirements"],
        confidence=0.78
    )
    print(f"   Decision: {reasoning_output.decision.value}")
    print(f"   Approved Amount: ₹{reasoning_output.amount:,.2f}")
    print(f"   Confidence: {reasoning_output.confidence}")
    print(f"   Justification: {reasoning_output.justification}")
    print()
    
    # Step 6: Final Output
    print("📋 Step 6: Building Final Output")
    final_output = FinalOutput(
        decision=reasoning_output.decision,
        amount=reasoning_output.amount,
        justification=reasoning_output.justification,
        traceability={
            "document_id": target_policy.policy_name,
            "clause_locations": [chunk.clause_location for chunk in retrieved_chunks],
            "policy_metadata": target_policy.metadata,
            "query_intent": query_understanding.intent.value,
            "confidence_scores": {
                "query_understanding": query_understanding.confidence,
                "policy_selection": target_policy.confidence,
                "reasoning": reasoning_output.confidence
            },
            "timestamp": datetime.now().isoformat()
        },
        metadata={
            "insurer": target_policy.insurer,
            "product_type": target_policy.product_type,
            "policy_type": target_policy.policy_type,
            "claim_type": query_understanding.claim_type.value,
            "structured_inputs": structured_inputs.model_dump(),
            "retrieved_chunks_count": len(retrieved_chunks)
        }
    )
    
    response = ChatbotResponse(
        output=final_output,
        processing_time=2.5,
        tokens_used=1250
    )
    
    print("✅ Final Response Generated!")
    print()
    
    # Display formatted output
    print("📊 Final Response:")
    print("-" * 40)
    print(f"Decision: {response.output.decision.value}")
    if response.output.amount:
        print(f"Amount: ₹{response.output.amount:,.2f}")
    print(f"Processing Time: {response.processing_time:.2f}s")
    print(f"Tokens Used: {response.tokens_used}")
    print()
    print("Justification:")
    print(response.output.justification)
    print()
    
    # Display traceability
    print("🔍 Traceability:")
    traceability = response.output.traceability
    print(f"  Document: {traceability['document_id']}")
    print(f"  Clauses: {', '.join(traceability['clause_locations'])}")
    print(f"  Confidence Scores:")
    for key, value in traceability['confidence_scores'].items():
        print(f"    {key.replace('_', ' ').title()}: {value:.2f}")
    print()
    
    # Display metadata
    print("📋 Metadata:")
    metadata = response.output.metadata
    print(f"  Insurer: {metadata['insurer']}")
    print(f"  Product: {metadata['product_type']}")
    print(f"  Type: {metadata['policy_type']}")
    print(f"  Claim Type: {metadata['claim_type']}")
    print(f"  Retrieved Chunks: {metadata['retrieved_chunks_count']}")
    
    return response

def demo_json_output():
    """Show the JSON output format"""
    print("\n" + "=" * 60)
    print("🔧 JSON Output Format")
    print("=" * 60)
    
    response = demo_system_flow()
    
    print("\n📄 Complete JSON Response:")
    print(json.dumps(response.model_dump(), indent=2))

def main():
    """Run the demo"""
    try:
        # Run the system flow demo
        demo_system_flow()
        
        # Show JSON output
        demo_json_output()
        
        print("\n" + "=" * 60)
        print("🎉 Demo completed successfully!")
        print("\n📋 To run the full system:")
        print("1. Set up OpenAI API key in .env file")
        print("2. Run: streamlit run streamlit_app.py")
        print("3. Or run: python api_server.py")
        
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 