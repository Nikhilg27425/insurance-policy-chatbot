import time
from typing import Dict, Any, List
from datetime import datetime

from models import (
    QueryUnderstanding, StructuredInputs, TargetPolicy, 
    RetrievedChunk, ReasoningOutput, FinalOutput, ChatbotRequest, ChatbotResponse
)
from agents import (
    QueryUnderstandingAgent, ParsingAgent, RoutingAgent, 
    RetrievalAgent, ReasoningAgent
)
from document_processor import DocumentProcessor

class MCPController:
    """Main Controller that orchestrates all agents and manages workflow"""
    
    def __init__(self, document_processor: DocumentProcessor):
        self.document_processor = document_processor
        
        # Initialize all agents
        self.query_understanding_agent = QueryUnderstandingAgent()
        self.parsing_agent = ParsingAgent()
        self.routing_agent = RoutingAgent()
        self.retrieval_agent = RetrievalAgent(document_processor)
        self.reasoning_agent = ReasoningAgent()
        
        # Track processing statistics
        self.stats = {
            "total_queries": 0,
            "successful_queries": 0,
            "failed_queries": 0,
            "average_processing_time": 0.0
        }
    
    def process_query(self, request: ChatbotRequest) -> ChatbotResponse:
        """Main processing pipeline"""
        start_time = time.time()
        
        try:
            # Step 1: Query Understanding
            print("🔍 Step 1: Understanding Query...")
            query_understanding = self.query_understanding_agent.understand_query(request.query)
            print(f"   Intent: {query_understanding.intent}, Confidence: {query_understanding.confidence}")
            
            # Step 2: Parsing
            print("📝 Step 2: Parsing Query...")
            structured_inputs = self.parsing_agent.parse_query(request.query)
            print(f"   Extracted: Age={structured_inputs.age}, Procedure={structured_inputs.procedure}")
            
            # Step 3: Routing
            print("🛣️ Step 3: Selecting Policy...")
            target_policy = self.routing_agent.select_policy(request.query, structured_inputs)
            print(f"   Selected: {target_policy.policy_name} ({target_policy.insurer})")
            
            # Step 4: Retrieval
            print("🔍 Step 4: Retrieving Relevant Clauses...")
            retrieved_chunks = self.retrieval_agent.retrieve_relevant_chunks(
                request.query, target_policy
            )
            print(f"   Retrieved {len(retrieved_chunks)} chunks")
            
            # Step 5: Reasoning
            print("🧠 Step 5: Generating Decision...")
            reasoning_output = self.reasoning_agent.reason(
                request.query, structured_inputs, retrieved_chunks, target_policy
            )
            print(f"   Decision: {reasoning_output.decision}, Confidence: {reasoning_output.confidence}")
            
            # Step 6: Build Final Output
            print("📋 Step 6: Building Final Output...")
            final_output = self._build_final_output(
                reasoning_output, retrieved_chunks, target_policy, 
                query_understanding, structured_inputs
            )
            
            processing_time = time.time() - start_time
            
            # Update statistics
            self._update_stats(processing_time, True)
            
            return ChatbotResponse(
                output=final_output,
                processing_time=processing_time,
                tokens_used=self._estimate_tokens(request.query, retrieved_chunks)
            )
            
        except Exception as e:
            print(f"❌ Error in processing: {e}")
            processing_time = time.time() - start_time
            
            # Create fallback response
            fallback_output = FinalOutput(
                decision="Pending",
                justification=f"Unable to process request: {str(e)}",
                traceability={
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                }
            )
            
            self._update_stats(processing_time, False)
            
            return ChatbotResponse(
                output=fallback_output,
                processing_time=processing_time,
                tokens_used=0
            )
    
    def _build_final_output(self, 
                           reasoning_output: ReasoningOutput,
                           retrieved_chunks: List[RetrievedChunk],
                           target_policy: TargetPolicy,
                           query_understanding: QueryUnderstanding,
                           structured_inputs: StructuredInputs) -> FinalOutput:
        """Build the final structured output with traceability"""
        
        # Collect clause references
        clause_locations = [chunk.clause_location for chunk in retrieved_chunks]
        document_ids = list(set([chunk.document_id for chunk in retrieved_chunks]))
        
        # Build traceability information
        traceability = {
            "document_id": document_ids[0] if document_ids else target_policy.policy_name,
            "clause_locations": clause_locations,
            "policy_metadata": target_policy.metadata,
            "query_intent": query_understanding.intent.value,
            "confidence_scores": {
                "query_understanding": query_understanding.confidence,
                "policy_selection": target_policy.confidence,
                "reasoning": reasoning_output.confidence
            },
            "timestamp": datetime.now().isoformat()
        }
        
        # Build metadata
        metadata = {
            "insurer": target_policy.insurer,
            "product_type": target_policy.product_type,
            "policy_type": target_policy.policy_type,
            "claim_type": query_understanding.claim_type.value if query_understanding.claim_type else None,
            "structured_inputs": structured_inputs.model_dump(),
            "retrieved_chunks_count": len(retrieved_chunks)
        }
        
        return FinalOutput(
            decision=reasoning_output.decision,
            amount=reasoning_output.amount,
            justification=reasoning_output.justification,
            traceability=traceability,
            metadata=metadata
        )
    
    def _estimate_tokens(self, query: str, retrieved_chunks: List[RetrievedChunk]) -> int:
        """Estimate token usage for the request"""
        # Rough estimation: 1 token ≈ 4 characters
        query_tokens = len(query) // 4
        context_tokens = sum(len(chunk.content) // 4 for chunk in retrieved_chunks)
        return query_tokens + context_tokens
    
    def _update_stats(self, processing_time: float, success: bool):
        """Update processing statistics"""
        self.stats["total_queries"] += 1
        
        if success:
            self.stats["successful_queries"] += 1
        else:
            self.stats["failed_queries"] += 1
        
        # Update average processing time
        total_time = self.stats["average_processing_time"] * (self.stats["total_queries"] - 1) + processing_time
        self.stats["average_processing_time"] = total_time / self.stats["total_queries"]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get processing statistics"""
        return self.stats.copy()
    
    def handle_fallback(self, query: str, error: str) -> ChatbotResponse:
        """Handle fallback when main processing fails"""
        print(f"🔄 Handling fallback for query: {query}")
        
        # Simple fallback: try to provide basic policy information
        try:
            # Just retrieve some general information
            retrieved_chunks = self.document_processor.search(query, top_k=2)
            
            fallback_output = FinalOutput(
                decision="Pending",
                justification=f"I'm having trouble processing your specific request. Here's some general information that might help: {retrieved_chunks[0].content[:200]}...",
                traceability={
                    "fallback": True,
                    "error": error,
                    "timestamp": datetime.now().isoformat()
                },
                metadata={
                    "fallback_response": True,
                    "retrieved_chunks_count": len(retrieved_chunks)
                }
            )
            
            return ChatbotResponse(
                output=fallback_output,
                processing_time=1.0,
                tokens_used=len(query) // 4
            )
            
        except Exception as e:
            # Ultimate fallback
            ultimate_fallback = FinalOutput(
                decision="Pending",
                justification="I'm currently unable to process your request. Please try again later or contact support.",
                traceability={
                    "ultimate_fallback": True,
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                }
            )
            
            return ChatbotResponse(
                output=ultimate_fallback,
                processing_time=0.5,
                tokens_used=0
            ) 