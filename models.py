from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class IntentType(str, Enum):
    CLAIM_APPROVAL = "claim_approval"
    PAYOUT = "payout"
    ELIGIBILITY = "eligibility"
    POLICY_INFO = "policy_info"
    GENERAL_QUERY = "general_query"

class ClaimType(str, Enum):
    SURGERY = "surgery"
    MATERNITY = "maternity"
    OPD = "opd"
    HOSPITALIZATION = "hospitalization"
    PREVENTIVE = "preventive"
    OTHER = "other"

class Decision(str, Enum):
    APPROVED = "Approved"
    REJECTED = "Rejected"
    PENDING = "Pending"

class QueryUnderstanding(BaseModel):
    intent: IntentType
    claim_type: Optional[ClaimType] = None
    confidence: float = Field(ge=0.0, le=1.0)
    entities: Dict[str, Any] = Field(default_factory=dict)

class StructuredInputs(BaseModel):
    age: Optional[int] = None
    procedure: Optional[str] = None
    location: Optional[str] = None
    hospital: Optional[str] = None
    diagnosis: Optional[str] = None
    amount: Optional[float] = None
    date: Optional[str] = None
    additional_info: Dict[str, Any] = Field(default_factory=dict)

class TargetPolicy(BaseModel):
    policy_name: str
    insurer: str
    product_type: str
    policy_type: str
    confidence: float = Field(ge=0.0, le=1.0)
    metadata: Dict[str, Any] = Field(default_factory=dict)

class RetrievedChunk(BaseModel):
    content: str
    document_id: str
    clause_location: str
    page_number: Optional[int] = None
    section: Optional[str] = None
    similarity_score: float

class ReasoningOutput(BaseModel):
    decision: Decision
    amount: Optional[float] = None
    justification: str
    clause_references: List[str] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)

class FinalOutput(BaseModel):
    decision: Decision
    amount: Optional[float] = None
    justification: str
    traceability: Dict[str, Any] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)

class ChatbotRequest(BaseModel):
    query: str
    user_context: Optional[Dict[str, Any]] = None

class ChatbotResponse(BaseModel):
    output: FinalOutput
    processing_time: float
    tokens_used: int 