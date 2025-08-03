import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")
    
    # Embedding Configuration
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    
    # Vector Database Configuration
    VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", "./vector_db")
    
    # Document Processing
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1000"))
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))
    
    # Retrieval Configuration
    TOP_K_CHUNKS = int(os.getenv("TOP_K_CHUNKS", "5"))
    
    # Policy Documents Path
    POLICY_DOCS_PATH = os.getenv("POLICY_DOCS_PATH", "./policy_documents")
    
    # Output Configuration
    OUTPUT_FORMAT = {
        "decision": "Approved/Rejected",
        "amount": "float or null",
        "justification": "string with clause references",
        "traceability": {
            "document_id": "string",
            "clause_location": "string",
            "tokens_used": "integer"
        }
    } 