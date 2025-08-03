import openai
from typing import List, Dict, Any, Optional
import re
from datetime import datetime

from config import Config
from models import (
    QueryUnderstanding, StructuredInputs, TargetPolicy, 
    RetrievedChunk, ReasoningOutput, IntentType, ClaimType, Decision
)

class QueryUnderstandingAgent:
    """Detects intent and categorizes queries"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)
    
    def understand_query(self, query: str) -> QueryUnderstanding:
        """Analyze query to detect intent and extract entities"""
        
        prompt = f"""
        Analyze the following insurance query and determine the intent and claim type.
        
        Query: "{query}"
        
        Possible intents:
        - claim_approval: User wants to know if a claim will be approved
        - payout: User wants to know payout amount
        - eligibility: User wants to check eligibility
        - policy_info: User wants general policy information
        - general_query: Other queries
        
        Possible claim types:
        - surgery: Surgical procedures
        - maternity: Maternity related claims
        - opd: Outpatient department
        - hospitalization: Hospital admission
        - preventive: Preventive care
        - other: Other types
        
        Return a JSON object with:
        {{
            "intent": "intent_type",
            "claim_type": "claim_type or null",
            "confidence": 0.0-1.0,
            "entities": {{}}
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model=Config.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )
            
            result = response.choices[0].message.content
            # Parse JSON from response
            import json
            data = json.loads(result)
            
            return QueryUnderstanding(
                intent=IntentType(data["intent"]),
                claim_type=ClaimType(data["claim_type"]) if data.get("claim_type") else None,
                confidence=data["confidence"],
                entities=data.get("entities", {})
            )
        except Exception as e:
            print(f"Error in query understanding: {e}")
            return QueryUnderstanding(
                intent=IntentType.GENERAL_QUERY,
                confidence=0.5,
                entities={}
            )

class ParsingAgent:
    """Extracts structured information from natural language queries"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)
    
    def parse_query(self, query: str) -> StructuredInputs:
        """Extract structured information from query"""
        
        prompt = f"""
        Extract structured information from the following insurance query:
        
        Query: "{query}"
        
        Extract the following information if mentioned:
        - age: patient age (integer)
        - procedure: medical procedure or treatment
        - location: hospital location or city
        - hospital: hospital name
        - diagnosis: medical diagnosis
        - amount: claim amount (float)
        - date: date of treatment (string)
        
        Return a JSON object with the extracted information:
        {{
            "age": null,
            "procedure": null,
            "location": null,
            "hospital": null,
            "diagnosis": null,
            "amount": null,
            "date": null,
            "additional_info": {{}}
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model=Config.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )
            
            result = response.choices[0].message.content
            import json
            data = json.loads(result)
            
            return StructuredInputs(**data)
        except Exception as e:
            print(f"Error in parsing: {e}")
            return StructuredInputs()

class RoutingAgent:
    """Selects appropriate policy documents based on query"""
    
    def __init__(self):
        self.policy_metadata = {
            "D1": {"insurer": "Bajaj", "product_type": "GHC", "policy_type": "individual"},
            "D2": {"insurer": "HDFC", "product_type": "Group", "policy_type": "group"},
            "D3": {"insurer": "Star", "product_type": "Family", "policy_type": "family"},
            "D4": {"insurer": "ICICI", "product_type": "Comprehensive", "policy_type": "individual"},
            "D5": {"insurer": "Max", "product_type": "Senior", "policy_type": "individual"}
        }
    
    def select_policy(self, query: str, structured_inputs: StructuredInputs) -> TargetPolicy:
        """Select the most appropriate policy document"""
        
        # Simple keyword-based routing
        query_lower = query.lower()
        
        # Check for insurer mentions
        for doc_id, metadata in self.policy_metadata.items():
            if metadata["insurer"].lower() in query_lower:
                return TargetPolicy(
                    policy_name=doc_id,
                    insurer=metadata["insurer"],
                    product_type=metadata["product_type"],
                    policy_type=metadata["policy_type"],
                    confidence=0.8,
                    metadata=metadata
                )
        
        # Check for policy type mentions
        if "group" in query_lower:
            for doc_id, metadata in self.policy_metadata.items():
                if metadata["policy_type"] == "group":
                    return TargetPolicy(
                        policy_name=doc_id,
                        insurer=metadata["insurer"],
                        product_type=metadata["product_type"],
                        policy_type=metadata["policy_type"],
                        confidence=0.7,
                        metadata=metadata
                    )
        
        # Default to first policy
        default_doc = "D1"
        default_metadata = self.policy_metadata[default_doc]
        
        return TargetPolicy(
            policy_name=default_doc,
            insurer=default_metadata["insurer"],
            product_type=default_metadata["product_type"],
            policy_type=default_metadata["policy_type"],
            confidence=0.5,
            metadata=default_metadata
        )

class RetrievalAgent:
    """Performs semantic search over policy documents"""
    
    def __init__(self, document_processor):
        self.document_processor = document_processor
    
    def retrieve_relevant_chunks(self, query: str, target_policy: TargetPolicy, top_k: int = None) -> List[RetrievedChunk]:
        """Retrieve relevant chunks from the selected policy"""
        
        # Enhance query with policy context
        enhanced_query = f"{query} {target_policy.insurer} {target_policy.product_type} {target_policy.policy_type}"
        
        # Perform search
        chunks = self.document_processor.search(enhanced_query, top_k)
        
        # Filter by target policy if possible
        filtered_chunks = [
            chunk for chunk in chunks 
            if target_policy.policy_name.lower() in chunk.document_id.lower()
        ]
        
        return filtered_chunks if filtered_chunks else chunks

class ReasoningAgent:
    """Combines information to generate decisions and justifications"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=Config.OPENAI_API_KEY)
    
    def reason(self, 
               query: str, 
               structured_inputs: StructuredInputs, 
               retrieved_chunks: List[RetrievedChunk],
               target_policy: TargetPolicy) -> ReasoningOutput:
        """Generate decision based on query and retrieved information"""
        
        # Prepare context from retrieved chunks
        context = "\n\n".join([
            f"Document: {chunk.document_id}, Location: {chunk.clause_location}\n{chunk.content}"
            for chunk in retrieved_chunks
        ])
        
        # Prepare structured inputs summary
        inputs_summary = ""
        if structured_inputs.age:
            inputs_summary += f"Age: {structured_inputs.age}\n"
        if structured_inputs.procedure:
            inputs_summary += f"Procedure: {structured_inputs.procedure}\n"
        if structured_inputs.hospital:
            inputs_summary += f"Hospital: {structured_inputs.hospital}\n"
        if structured_inputs.amount:
            inputs_summary += f"Amount: {structured_inputs.amount}\n"
        
        prompt = f"""
        You are an insurance claim processor. Based on the following information, determine if a claim should be approved or rejected.

        Original Query: "{query}"
        
        Structured Information:
        {inputs_summary}
        
        Policy Information:
        Insurer: {target_policy.insurer}
        Product: {target_policy.product_type}
        Type: {target_policy.policy_type}
        
        Relevant Policy Clauses:
        {context}
        
        Please provide:
        1. Decision: Approved, Rejected, or Pending
        2. Amount: If approved, specify the approved amount (null if rejected)
        3. Justification: Detailed explanation with specific clause references
        4. Confidence: Your confidence in this decision (0.0-1.0)
        
        Return as JSON:
        {{
            "decision": "Approved/Rejected/Pending",
            "amount": null,
            "justification": "detailed explanation with clause references",
            "clause_references": ["list of referenced clauses"],
            "confidence": 0.0
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model=Config.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1
            )
            
            result = response.choices[0].message.content
            import json
            data = json.loads(result)
            
            return ReasoningOutput(
                decision=Decision(data["decision"]),
                amount=data.get("amount"),
                justification=data["justification"],
                clause_references=data.get("clause_references", []),
                confidence=data["confidence"]
            )
        except Exception as e:
            print(f"Error in reasoning: {e}")
            return ReasoningOutput(
                decision=Decision.PENDING,
                justification="Unable to process request due to technical error",
                confidence=0.0
            ) 