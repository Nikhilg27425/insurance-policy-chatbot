import os
import pypdf
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import json
from pathlib import Path

from config import Config
from models import RetrievedChunk

class DocumentProcessor:
    def __init__(self):
        self.embedding_model = SentenceTransformer(Config.EMBEDDING_MODEL)
        self.vector_db_path = Config.VECTOR_DB_PATH
        self.chunk_size = Config.CHUNK_SIZE
        self.chunk_overlap = Config.CHUNK_OVERLAP
        
        # Create vector database directory
        os.makedirs(self.vector_db_path, exist_ok=True)
        
        # Initialize FAISS index
        self.index = None
        self.documents = []
        self.metadata = []
        
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file"""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = pypdf.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text
        except Exception as e:
            print(f"Error extracting text from {pdf_path}: {e}")
            return ""
    
    def chunk_text(self, text: str, document_id: str) -> List[Dict[str, Any]]:
        """Split text into overlapping chunks"""
        chunks = []
        words = text.split()
        
        for i in range(0, len(words), self.chunk_size - self.chunk_overlap):
            chunk_words = words[i:i + self.chunk_size]
            chunk_text = " ".join(chunk_words)
            
            if chunk_text.strip():
                chunks.append({
                    "content": chunk_text,
                    "document_id": document_id,
                    "chunk_id": len(chunks),
                    "start_word": i,
                    "end_word": min(i + self.chunk_size, len(words))
                })
        
        return chunks
    
    def create_embeddings(self, chunks: List[Dict[str, Any]]) -> np.ndarray:
        """Create embeddings for text chunks"""
        texts = [chunk["content"] for chunk in chunks]
        embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
        return embeddings
    
    def process_policy_document(self, pdf_path: str, metadata: Dict[str, Any]) -> bool:
        """Process a single policy document"""
        print(f"Processing document: {pdf_path}")
        
        # Extract text
        text = self.extract_text_from_pdf(pdf_path)
        if not text:
            return False
        
        # Create chunks
        document_id = metadata.get("document_id", Path(pdf_path).stem)
        chunks = self.chunk_text(text, document_id)
        
        if not chunks:
            return False
        
        # Create embeddings
        embeddings = self.create_embeddings(chunks)
        
        # Add to documents and metadata
        for i, chunk in enumerate(chunks):
            chunk_metadata = {
                **metadata,
                "chunk_id": chunk["chunk_id"],
                "start_word": chunk["start_word"],
                "end_word": chunk["end_word"]
            }
            
            self.documents.append(chunk)
            self.metadata.append(chunk_metadata)
        
        # Update FAISS index
        if self.index is None:
            dimension = embeddings.shape[1]
            self.index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
        
        self.index.add(embeddings.astype('float32'))
        
        print(f"Added {len(chunks)} chunks from {pdf_path}")
        return True
    
    def save_vector_database(self):
        """Save the vector database to disk"""
        if self.index is not None:
            # Save FAISS index
            faiss.write_index(self.index, os.path.join(self.vector_db_path, "faiss_index.bin"))
            
            # Save documents and metadata
            with open(os.path.join(self.vector_db_path, "documents.json"), 'w') as f:
                json.dump(self.documents, f, indent=2)
            
            with open(os.path.join(self.vector_db_path, "metadata.json"), 'w') as f:
                json.dump(self.metadata, f, indent=2)
            
            print(f"Vector database saved to {self.vector_db_path}")
    
    def load_vector_database(self):
        """Load the vector database from disk"""
        index_path = os.path.join(self.vector_db_path, "faiss_index.bin")
        documents_path = os.path.join(self.vector_db_path, "documents.json")
        metadata_path = os.path.join(self.vector_db_path, "metadata.json")
        
        if all(os.path.exists(p) for p in [index_path, documents_path, metadata_path]):
            self.index = faiss.read_index(index_path)
            
            with open(documents_path, 'r') as f:
                self.documents = json.load(f)
            
            with open(metadata_path, 'r') as f:
                self.metadata = json.load(f)
            
            print(f"Vector database loaded from {self.vector_db_path}")
            return True
        return False
    
    def search(self, query: str, top_k: int = None) -> List[RetrievedChunk]:
        """Search for relevant chunks"""
        if self.index is None:
            return []
        
        if top_k is None:
            top_k = Config.TOP_K_CHUNKS
        
        # Create query embedding
        query_embedding = self.embedding_model.encode([query])
        
        # Search
        scores, indices = self.index.search(query_embedding.astype('float32'), top_k)
        
        # Format results
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.documents):
                doc = self.documents[idx]
                meta = self.metadata[idx]
                
                chunk = RetrievedChunk(
                    content=doc["content"],
                    document_id=doc["document_id"],
                    clause_location=f"Chunk {doc['chunk_id']}",
                    page_number=meta.get("page_number"),
                    section=meta.get("section"),
                    similarity_score=float(score)
                )
                results.append(chunk)
        
        return results

def process_all_policy_documents():
    """Process all PDF documents in the policy documents directory"""
    processor = DocumentProcessor()
    
    # Try to load existing database
    if processor.load_vector_database():
        print("Using existing vector database")
        return processor
    
    # Process PDF documents
    pdf_files = [f for f in os.listdir(".") if f.endswith('.pdf')]
    
    for pdf_file in pdf_files:
        # Extract metadata from filename
        metadata = {
            "document_id": pdf_file.replace('.pdf', ''),
            "filename": pdf_file,
            "insurer": "Unknown",  # Could be extracted from content
            "product_type": "Unknown",
            "policy_type": "Unknown"
        }
        
        processor.process_policy_document(pdf_file, metadata)
    
    # Save the database
    processor.save_vector_database()
    
    return processor 