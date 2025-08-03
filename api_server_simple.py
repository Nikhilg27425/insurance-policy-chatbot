from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional
import uvicorn
from datetime import datetime

# Initialize FastAPI app
app = FastAPI(
    title="Insurance Policy Chatbot API (Simple)",
    description="AI-powered chatbot for processing insurance policy queries - Mock Mode",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str
    user_context: Optional[Dict[str, Any]] = None

class QueryResponse(BaseModel):
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    processing_time: float
    tokens_used: int

class StatsResponse(BaseModel):
    total_queries: int
    successful_queries: int
    failed_queries: int
    average_processing_time: float
    success_rate: float

# Global stats
stats = {
    "total_queries": 0,
    "successful_queries": 0,
    "failed_queries": 0,
    "average_processing_time": 0.0
}

def get_mock_response(query: str) -> Dict[str, Any]:
    """Generate mock responses based on query content"""
    query_lower = query.lower()
    
    if "heart surgery" in query_lower or "surgery" in query_lower:
        return {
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
                        "amount": 250000.0
                    },
                    "retrieved_chunks_count": 3
                }
            },
            "processing_time": 2.5,
            "tokens_used": 1250
        }
    elif "maternity" in query_lower:
        return {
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
    elif "opd" in query_lower or "outpatient" in query_lower:
        return {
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
    elif "dental" in query_lower:
        return {
            "output": {
                "decision": "Rejected",
                "amount": None,
                "justification": "Dental treatment is not covered under the basic health insurance policy. However, you may be eligible for dental coverage under a separate dental rider or comprehensive policy.",
                "traceability": {
                    "document_id": "D1",
                    "clause_locations": ["Chunk 25"],
                    "confidence_scores": {
                        "query_understanding": 0.75,
                        "policy_selection": 0.80,
                        "reasoning": 0.85
                    }
                },
                "metadata": {
                    "insurer": "Bajaj",
                    "product_type": "GHC",
                    "policy_type": "individual",
                    "claim_type": "dental"
                }
            },
            "processing_time": 1.5,
            "tokens_used": 800
        }
    else:
        return {
            "output": {
                "decision": "Pending",
                "amount": None,
                "justification": "I need more information to process your query. Please provide details about the specific treatment, policy type, and claim amount.",
                "traceability": {
                    "document_id": "General",
                    "clause_locations": [],
                    "confidence_scores": {
                        "query_understanding": 0.50,
                        "policy_selection": 0.50,
                        "reasoning": 0.50
                    }
                },
                "metadata": {
                    "insurer": "Unknown",
                    "product_type": "Unknown",
                    "policy_type": "Unknown",
                    "claim_type": "general"
                }
            },
            "processing_time": 0.5,
            "tokens_used": 200
        }

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Insurance Policy Chatbot API (Simple Mode)",
        "version": "1.0.0",
        "status": "running",
        "mode": "mock (no API key required)",
        "endpoints": {
            "/query": "POST - Process insurance queries",
            "/stats": "GET - Get processing statistics",
            "/health": "GET - Health check",
            "/policies": "GET - Available policies"
        }
    }

@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Process an insurance policy query"""
    import time
    start_time = time.time()
    
    try:
        # Get mock response
        response = get_mock_response(request.query)
        processing_time = time.time() - start_time
        
        # Update statistics
        stats["total_queries"] += 1
        stats["successful_queries"] += 1
        
        # Update average processing time
        total_time = stats["average_processing_time"] * (stats["total_queries"] - 1) + processing_time
        stats["average_processing_time"] = total_time / stats["total_queries"]
        
        return QueryResponse(
            success=True,
            data=response,
            processing_time=processing_time,
            tokens_used=response["tokens_used"]
        )
        
    except Exception as e:
        processing_time = time.time() - start_time
        stats["total_queries"] += 1
        stats["failed_queries"] += 1
        
        return QueryResponse(
            success=False,
            error=str(e),
            processing_time=processing_time,
            tokens_used=0
        )

@app.get("/stats", response_model=StatsResponse)
async def get_stats():
    """Get processing statistics"""
    total = stats["total_queries"]
    success_rate = (stats["successful_queries"] / max(total, 1)) * 100
    
    return StatsResponse(
        total_queries=total,
        successful_queries=stats["successful_queries"],
        failed_queries=stats["failed_queries"],
        average_processing_time=stats["average_processing_time"],
        success_rate=success_rate
    )

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "mode": "mock",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/policies")
async def get_available_policies():
    """Get information about available policy documents"""
    policies = [
        {
            "document_id": "D1",
            "insurer": "Bajaj",
            "product_type": "GHC",
            "policy_type": "individual"
        },
        {
            "document_id": "D2",
            "insurer": "HDFC",
            "product_type": "Group",
            "policy_type": "group"
        },
        {
            "document_id": "D3",
            "insurer": "Star",
            "product_type": "Family",
            "policy_type": "family"
        },
        {
            "document_id": "D4",
            "insurer": "ICICI",
            "product_type": "Comprehensive",
            "policy_type": "individual"
        },
        {
            "document_id": "D5",
            "insurer": "Max",
            "product_type": "Senior",
            "policy_type": "individual"
        }
    ]
    
    return {
        "policies": policies,
        "total_policies": len(policies)
    }

if __name__ == "__main__":
    uvicorn.run(
        "api_server_simple:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 