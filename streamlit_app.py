import streamlit as st
import json
import time
from datetime import datetime

from document_processor import process_all_policy_documents
from mcp_controller import MCPController
from models import ChatbotRequest

# Page configuration
st.set_page_config(
    page_title="Insurance Policy Chatbot",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .decision-approved {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .decision-rejected {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .decision-pending {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .traceability-box {
        background-color: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def initialize_system():
    """Initialize the document processor and controller"""
    with st.spinner("Initializing system and processing policy documents..."):
        document_processor = process_all_policy_documents()
        controller = MCPController(document_processor)
        return controller

def display_decision(output):
    """Display the decision with appropriate styling"""
    decision = output.decision
    amount = output.amount
    
    if decision == "Approved":
        st.markdown(f"""
        <div class="decision-approved">
            <h3>✅ Decision: {decision}</h3>
            {f'<p><strong>Approved Amount:</strong> ₹{amount:,.2f}</p>' if amount else ''}
        </div>
        """, unsafe_allow_html=True)
    elif decision == "Rejected":
        st.markdown(f"""
        <div class="decision-rejected">
            <h3>❌ Decision: {decision}</h3>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="decision-pending">
            <h3>⏳ Decision: {decision}</h3>
        </div>
        """, unsafe_allow_html=True)

def display_justification(output):
    """Display the justification"""
    st.subheader("📋 Justification")
    st.write(output.justification)

def display_traceability(output):
    """Display traceability information"""
    st.subheader("🔍 Traceability")
    
    traceability = output.traceability
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Document ID:**", traceability.get("document_id", "N/A"))
        st.write("**Query Intent:**", traceability.get("query_intent", "N/A"))
        st.write("**Timestamp:**", traceability.get("timestamp", "N/A"))
    
    with col2:
        confidence_scores = traceability.get("confidence_scores", {})
        if confidence_scores:
            st.write("**Confidence Scores:**")
            for key, value in confidence_scores.items():
                st.write(f"  - {key.replace('_', ' ').title()}: {value:.2f}")

def display_metadata(output):
    """Display metadata information"""
    st.subheader("📊 Metadata")
    
    metadata = output.metadata
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Insurer:**", metadata.get("insurer", "N/A"))
        st.write("**Product Type:**", metadata.get("product_type", "N/A"))
        st.write("**Policy Type:**", metadata.get("policy_type", "N/A"))
    
    with col2:
        st.write("**Claim Type:**", metadata.get("claim_type", "N/A"))
        st.write("**Retrieved Chunks:**", metadata.get("retrieved_chunks_count", 0))

def main():
    # Header
    st.markdown('<h1 class="main-header">🏥 Insurance Policy Chatbot</h1>', unsafe_allow_html=True)
    
    # Initialize system
    controller = initialize_system()
    
    # Sidebar
    st.sidebar.title("🤖 Chatbot Controls")
    
    # Example queries
    st.sidebar.subheader("💡 Example Queries")
    example_queries = [
        "Will my heart surgery claim be approved? I'm 45 years old and the procedure costs ₹2,50,000",
        "What's the payout for maternity coverage under Bajaj Allianz policy?",
        "Am I eligible for OPD coverage? I have a group mediclaim policy",
        "What's covered under my family health insurance policy?",
        "Can I claim for dental treatment? The cost is ₹15,000"
    ]
    
    selected_example = st.sidebar.selectbox(
        "Choose an example:",
        ["Select an example..."] + example_queries
    )
    
    # Statistics
    st.sidebar.subheader("📈 Statistics")
    stats = controller.get_stats()
    st.sidebar.metric("Total Queries", stats["total_queries"])
    st.sidebar.metric("Success Rate", f"{stats['successful_queries']/max(stats['total_queries'], 1)*100:.1f}%")
    st.sidebar.metric("Avg Processing Time", f"{stats['average_processing_time']:.2f}s")
    
    # Main chat interface
    st.subheader("💬 Ask about your insurance policy")
    
    # Query input
    if selected_example != "Select an example...":
        query = st.text_area("Your query:", value=selected_example, height=100)
    else:
        query = st.text_area("Your query:", placeholder="e.g., Will my surgery claim be approved? I'm 45 years old and the procedure costs ₹2,50,000", height=100)
    
    # Process button
    if st.button("🚀 Process Query", type="primary"):
        if query.strip():
            # Create request
            request = ChatbotRequest(query=query.strip())
            
            # Process with progress indicator
            with st.spinner("Processing your query..."):
                response = controller.process_query(request)
            
            # Display results
            st.success(f"✅ Query processed in {response.processing_time:.2f} seconds")
            
            # Display decision
            display_decision(response.output)
            
            # Display justification
            display_justification(response.output)
            
            # Display traceability
            display_traceability(response.output)
            
            # Display metadata
            display_metadata(response.output)
            
            # Raw JSON (expandable)
            with st.expander("🔧 Raw JSON Response"):
                st.json(response.dict())
            
            # Processing details
            st.info(f"📊 Processing Details: {response.tokens_used} estimated tokens used")
            
        else:
            st.error("Please enter a query to process.")

if __name__ == "__main__":
    main() 