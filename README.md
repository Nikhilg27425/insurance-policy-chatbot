# 🏥 Insurance Policy Chatbot

An AI-powered chatbot system designed to process natural language queries about insurance policies and generate structured outputs for claim processing, eligibility checks, and policy information.

## 🏗️ System Architecture

The system follows a multi-agent architecture with the following components:

### Core Components

1. **MCP Controller** - Central orchestrator that manages agent execution and handles fallback flows
2. **Query Understanding Agent** - Detects user intent and categorizes queries
3. **Parsing Agent** - Extracts structured information (age, procedure, location, etc.)
4. **Routing Agent** - Selects appropriate policy documents based on query
5. **Retrieval Agent** - Performs semantic search over policy documents
6. **Reasoning Agent** - Combines information to generate decisions and justifications
7. **Output Builder** - Wraps results into standardized JSON format with traceability

### Data Flow

```
Natural Language Query → MCP Controller → [Query Understanding + Routing + Parsing] → Retrieval → Reasoning → Final JSON Output
```

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| **Chatbot Interface** | Streamlit / FastAPI |
| **Embedding + Retrieval** | FAISS + SentenceTransformers |
| **Agents + Control Flow** | Custom Python orchestrator |
| **LLM Reasoning** | OpenAI GPT-4o |
| **Vector Database** | FAISS (in-memory) |
| **Document Processing** | PyPDF + SentenceTransformers |

## 📋 Features

- **Multi-Policy Support**: Handle multiple insurance policies with metadata-based filtering
- **Semantic Search**: Advanced retrieval using embeddings
- **Structured Output**: Standardized JSON responses with traceability
- **Fallback Handling**: Robust error handling and fallback mechanisms
- **Real-time Processing**: Fast query processing with progress tracking
- **Comprehensive Logging**: Detailed traceability and confidence scores

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- OpenAI API key
- PDF policy documents

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd BAJAJ_HACKATHON
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp env_example.txt .env
   # Edit .env with your OpenAI API key
   ```

4. **Add your policy documents**
   - Place PDF policy documents in the root directory
   - The system will automatically process them on first run

### Running the Application

#### Option 1: Streamlit Interface (Recommended for testing)

```bash
streamlit run streamlit_app.py
```

#### Option 2: FastAPI Server

```bash
python api_server.py
```

The API will be available at `http://localhost:8000`

## 📖 Usage

### Example Queries

1. **Claim Approval**
   ```
   "Will my heart surgery claim be approved? I'm 45 years old and the procedure costs ₹2,50,000"
   ```

2. **Payout Information**
   ```
   "What's the payout for maternity coverage under Bajaj Allianz policy?"
   ```

3. **Eligibility Check**
   ```
   "Am I eligible for OPD coverage? I have a group mediclaim policy"
   ```

4. **Policy Information**
   ```
   "What's covered under my family health insurance policy?"
   ```

### API Endpoints

#### Process Query
```bash
POST /query
{
  "query": "Will my surgery claim be approved?",
  "user_context": {}
}
```

#### Get Statistics
```bash
GET /stats
```

#### Health Check
```bash
GET /health
```

#### Available Policies
```bash
GET /policies
```

## 📊 Output Format

The system returns structured JSON responses with:

```json
{
  "decision": "Approved/Rejected/Pending",
  "amount": 250000.0,
  "justification": "Detailed explanation with clause references",
  "traceability": {
    "document_id": "D1",
    "clause_locations": ["Chunk 5", "Chunk 12"],
    "confidence_scores": {
      "query_understanding": 0.85,
      "policy_selection": 0.90,
      "reasoning": 0.78
    }
  },
  "metadata": {
    "insurer": "Bajaj",
    "product_type": "GHC",
    "policy_type": "individual",
    "claim_type": "surgery"
  }
}
```

## 🔧 Configuration

Key configuration options in `config.py`:

- **Chunk Size**: Text chunk size for document processing (default: 1000)
- **Chunk Overlap**: Overlap between chunks (default: 200)
- **Top K Chunks**: Number of relevant chunks to retrieve (default: 5)
- **Embedding Model**: Sentence transformer model for embeddings
- **LLM Model**: OpenAI model for reasoning (default: gpt-4o)

## 📁 Project Structure

```
BAJAJ_HACKATHON/
├── config.py              # Configuration management
├── models.py              # Pydantic data models
├── document_processor.py  # PDF processing and embeddings
├── agents.py              # Individual agent implementations
├── mcp_controller.py      # Main orchestrator
├── streamlit_app.py       # Streamlit web interface
├── api_server.py          # FastAPI server
├── requirements.txt       # Python dependencies
├── env_example.txt        # Environment variables template
├── README.md             # This file
└── D1.pdf - D5.pdf       # Policy documents
```

## 🧪 Testing

### Test the System

1. **Start the Streamlit app**
   ```bash
   streamlit run streamlit_app.py
   ```

2. **Try example queries** from the sidebar

3. **Check the API** (if running FastAPI)
   ```bash
   curl -X POST "http://localhost:8000/query" \
        -H "Content-Type: application/json" \
        -d '{"query": "Will my surgery claim be approved?"}'
   ```

## 🔍 Monitoring

The system provides comprehensive monitoring:

- **Processing Statistics**: Success rate, average processing time
- **Confidence Scores**: For each agent's output
- **Traceability**: Document references and clause locations
- **Token Usage**: Estimated token consumption

## 🚨 Troubleshooting

### Common Issues

1. **OpenAI API Key Error**
   - Ensure your API key is set in the `.env` file
   - Check API key validity and quota

2. **PDF Processing Errors**
   - Ensure PDFs are not password-protected
   - Check file permissions

3. **Memory Issues**
   - Reduce chunk size in configuration
   - Use smaller embedding models

4. **Slow Processing**
   - Check internet connection for OpenAI API
   - Consider using local LLM alternatives

## 🔮 Future Enhancements

- **Multi-language Support**: Support for regional languages
- **Voice Interface**: Speech-to-text integration
- **Advanced Analytics**: Claim pattern analysis
- **Integration APIs**: Connect with insurance company systems
- **Mobile App**: React Native mobile interface
- **Advanced Reasoning**: Multi-step reasoning chains

## 📄 License

This project is developed for the Bajaj Hackathon.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For support and questions, please contact the development team. 