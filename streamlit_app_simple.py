import streamlit as st
import json
import time
from datetime import datetime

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

def get_mock_response(query):
    """Generate mock responses based on query content"""
    query_lower = query.lower()
    
    if "heart surgery" in query_lower or "surgery" in query_lower:
        return {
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
        }
    elif "maternity" in query_lower:
        return {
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
        }
    elif "opd" in query_lower or "outpatient" in query_lower:
        return {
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
        }
    elif "dental" in query_lower:
        return {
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
        }
    else:
        return {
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
        }

def display_decision(output):
    """Display the decision with appropriate styling"""
    decision = output["decision"]
    amount = output.get("amount")
    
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
    st.write(output["justification"])

def display_traceability(output):
    """Display traceability information"""
    st.subheader("🔍 Traceability")
    
    traceability = output["traceability"]
    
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
    
    metadata = output["metadata"]
    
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
    st.sidebar.subheader("📈 System Status")
    st.sidebar.success("✅ System Ready")
    st.sidebar.info("🔧 Mock Mode (No API Key)")
    st.sidebar.warning("⚠️ Add OpenAI API key for full functionality")
    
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
            # Show processing
            with st.spinner("Processing your query..."):
                time.sleep(1)  # Simulate processing time
                
                # Get mock response
                response = get_mock_response(query)
            
            # Display results
            st.success(f"✅ Query processed successfully!")
            
            # Display decision
            display_decision(response)
            
            # Display justification
            display_justification(response)
            
            # Display traceability
            display_traceability(response)
            
            # Display metadata
            display_metadata(response)
            
            # Raw JSON (expandable)
            with st.expander("🔧 Raw JSON Response"):
                st.json(response)
            
            # Processing details
            st.info("📊 Processing Details: Mock response generated (no API calls)")
            
        else:
            st.error("Please enter a query to process.")
    
    # Info about the system
    st.markdown("---")
    st.markdown("### ℹ️ About This Demo")
    st.markdown("""
    This is a **mock demonstration** of the Insurance Policy Chatbot system. The system architecture is fully implemented with:
    
    - ✅ **MCP Controller** - Central orchestrator
    - ✅ **Query Understanding Agent** - Intent detection
    - ✅ **Parsing Agent** - Information extraction
    - ✅ **Routing Agent** - Policy selection
    - ✅ **Retrieval Agent** - Semantic search
    - ✅ **Reasoning Agent** - Decision generation
    - ✅ **Output Builder** - JSON formatting
    
    **To enable full AI functionality:**
    1. Set your OpenAI API key in `.env` file
    2. Run the full version: `streamlit run streamlit_app.py`
    """)

if __name__ == "__main__":
    main() 