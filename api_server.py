from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional
import uvicorn

from document_processor import process_all_policy_documents
from mcp_controller import MCPController
from models import ChatbotRequest, ChatbotResponse

# Initialize FastAPI app
app = FastAPI(
    title="Insurance Policy Chatbot API",
    description="AI-powered chatbot for processing insurance policy queries",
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

# Global controller instance
controller = None

@app.on_event("startup")
async def startup_event():
    """Initialize the system on startup"""
    global controller
    print("🚀 Initializing Insurance Policy Chatbot...")
    document_processor = process_all_policy_documents()
    controller = MCPController(document_processor)
    print("✅ System initialized successfully!")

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

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Insurance Policy Chatbot API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "/query": "POST - Process insurance queries",
            "/stats": "GET - Get processing statistics",
            "/health": "GET - Health check"
        }
    }

@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Process an insurance policy query"""
    if not controller:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    try:
        # Convert to internal request format
        chatbot_request = ChatbotRequest(
            query=request.query,
            user_context=request.user_context
        )
        
        # Process the query
        response = controller.process_query(chatbot_request)
        
        return QueryResponse(
            success=True,
            data=response.model_dump(),
            processing_time=response.processing_time,
            tokens_used=response.tokens_used
        )
        
    except Exception as e:
        return QueryResponse(
            success=False,
            error=str(e),
            processing_time=0.0,
            tokens_used=0
        )

@app.get("/stats", response_model=StatsResponse)
async def get_stats():
    """Get processing statistics"""
    if not controller:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    stats = controller.get_stats()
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
        "system_initialized": controller is not None,
        "timestamp": "2024-01-01T00:00:00Z"
    }

@app.get("/policies")
async def get_available_policies():
    """Get information about available policy documents"""
    if not controller:
        raise HTTPException(status_code=503, detail="System not initialized")
    
    # Get policy metadata from routing agent
    policy_metadata = controller.routing_agent.policy_metadata
    
    policies = []
    for doc_id, metadata in policy_metadata.items():
        policies.append({
            "document_id": doc_id,
            "insurer": metadata["insurer"],
            "product_type": metadata["product_type"],
            "policy_type": metadata["policy_type"]
        })
    
    return {
        "policies": policies,
        "total_policies": len(policies)
    }

if __name__ == "__main__":
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 