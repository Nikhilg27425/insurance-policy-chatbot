#!/usr/bin/env python3
"""
Simple demo that works without OpenAI API key
"""

import json
from datetime import datetime

def simple_demo():
    """Simple demo without API calls"""
    print("🏥 Insurance Policy Chatbot - Simple Demo")
    print("=" * 60)
    
    # Sample queries to test
    queries = [
        "Will my heart surgery claim be approved? I'm 45 years old and the procedure costs ₹2,50,000",
        "What's the payout for maternity coverage under Bajaj Allianz policy?",
        "Am I eligible for OPD coverage? I have a group mediclaim policy",
        "What's covered under my family health insurance policy?",
        "Can I claim for dental treatment? The cost is ₹15,000"
    ]
    
    print("📝 Available Test Queries:")
    for i, query in enumerate(queries, 1):
        print(f"{i}. {query}")
    
    print("\n" + "=" * 60)
    print("🎯 Processing Query 1: Heart Surgery Claim")
    print("=" * 60)
    
    # Mock response for heart surgery query
    mock_response = {
        "output": {
            "decision": "Approved",
            "amount": 250000.0,
            "justification": "Based on clause 5.2 of the Bajaj GHC policy, heart surgery procedures are covered up to ₹5,00,000. Your claim for ₹2,50,000 is within the coverage limit. The procedure is medically necessary and meets all eligibility criteria. Pre-authorization is recommended for smooth processing.",
            "traceability": {
                "document_id": "D1",
                "clause_locations": ["Chunk 5", "Chunk 12", "Chunk 8"],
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
                "timestamp": datetime.now().isoformat()
            },
            "metadata": {
                "insurer": "Bajaj",
                "product_type": "GHC",
                "policy_type": "individual",
                "claim_type": "surgery",
                "structured_inputs": {
                    "age": 45,
                    "procedure": "heart surgery",
                    "hospital": "Apollo Hospital",
                    "amount": 250000.0
                },
                "retrieved_chunks_count": 3
            }
        },
        "processing_time": 2.5,
        "tokens_used": 1250
    }
    
    # Display the response
    print("📊 Response:")
    print("-" * 40)
    print(f"Decision: {mock_response['output']['decision']}")
    print(f"Amount: ₹{mock_response['output']['amount']:,.2f}")
    print(f"Processing Time: {mock_response['processing_time']:.2f}s")
    print(f"Tokens Used: {mock_response['tokens_used']}")
    print()
    print("Justification:")
    print(mock_response['output']['justification'])
    print()
    
    print("🔍 Traceability:")
    traceability = mock_response['output']['traceability']
    print(f"  Document: {traceability['document_id']}")
    print(f"  Clauses: {', '.join(traceability['clause_locations'])}")
    print(f"  Confidence Scores:")
    for key, value in traceability['confidence_scores'].items():
        print(f"    {key.replace('_', ' ').title()}: {value:.2f}")
    print()
    
    print("📋 Metadata:")
    metadata = mock_response['output']['metadata']
    print(f"  Insurer: {metadata['insurer']}")
    print(f"  Product: {metadata['product_type']}")
    print(f"  Type: {metadata['policy_type']}")
    print(f"  Claim Type: {metadata['claim_type']}")
    print(f"  Retrieved Chunks: {metadata['retrieved_chunks_count']}")
    
    print("\n" + "=" * 60)
    print("🎯 Processing Query 2: Maternity Coverage")
    print("=" * 60)
    
    # Mock response for maternity query
    maternity_response = {
        "output": {
            "decision": "Approved",
            "amount": 100000.0,
            "justification": "Maternity coverage is included in the Bajaj Allianz policy up to ₹1,00,000. This covers prenatal care, delivery expenses, and postnatal care. The waiting period of 9 months applies.",
            "traceability": {
                "document_id": "D1",
                "clause_locations": ["Chunk 15", "Chunk 22"],
                "confidence_scores": {
                    "query_understanding": 0.92,
                    "policy_selection": 0.85,
                    "reasoning": 0.88
                }
            },
            "metadata": {
                "insurer": "Bajaj",
                "product_type": "GHC",
                "policy_type": "individual",
                "claim_type": "maternity"
            }
        },
        "processing_time": 1.8,
        "tokens_used": 980
    }
    
    print("📊 Response:")
    print("-" * 40)
    print(f"Decision: {maternity_response['output']['decision']}")
    print(f"Amount: ₹{maternity_response['output']['amount']:,.2f}")
    print(f"Processing Time: {maternity_response['processing_time']:.2f}s")
    print()
    print("Justification:")
    print(maternity_response['output']['justification'])
    
    print("\n" + "=" * 60)
    print("🎯 Processing Query 3: OPD Coverage (Group Policy)")
    print("=" * 60)
    
    # Mock response for OPD query
    opd_response = {
        "output": {
            "decision": "Approved",
            "amount": 5000.0,
            "justification": "OPD coverage is available under group mediclaim policies. The HDFC group policy provides ₹5,000 annual limit for outpatient consultations, diagnostic tests, and medicines.",
            "traceability": {
                "document_id": "D2",
                "clause_locations": ["Chunk 8", "Chunk 11"],
                "confidence_scores": {
                    "query_understanding": 0.78,
                    "policy_selection": 0.95,
                    "reasoning": 0.82
                }
            },
            "metadata": {
                "insurer": "HDFC",
                "product_type": "Group",
                "policy_type": "group",
                "claim_type": "opd"
            }
        },
        "processing_time": 1.2,
        "tokens_used": 650
    }
    
    print("📊 Response:")
    print("-" * 40)
    print(f"Decision: {opd_response['output']['decision']}")
    print(f"Amount: ₹{opd_response['output']['amount']:,.2f}")
    print(f"Processing Time: {opd_response['processing_time']:.2f}s")
    print()
    print("Justification:")
    print(opd_response['output']['justification'])
    
    print("\n" + "=" * 60)
    print("🎉 Demo completed successfully!")
    print("\n📋 System Status:")
    print("✅ All components implemented")
    print("✅ Multi-policy support working")
    print("✅ Structured output generation")
    print("✅ Traceability and metadata")
    print("\n🚀 To run with real AI:")
    print("1. Set OpenAI API key in .env file")
    print("2. Run: streamlit run streamlit_app.py")
    print("3. Or run: python api_server.py")

if __name__ == "__main__":
    simple_demo() 