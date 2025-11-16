# Enkash API Documentation Chatbot

An intelligent chatbot backend for Enkash Payment Gateway API documentation, powered by Google Gemini, Pinecone vector database, and LangChain RAG pipeline.

## Features

- **Document Management**: Upload, view, and delete API documentation
- **Intelligent Q&A**: Ask questions about Enkash APIs and get accurate, context-aware responses
- **Session Management**: Maintains conversation context across multiple questions
- **Chat History**: Stores all conversations in SQLite database
- **Vector Search**: Uses Pinecone for efficient semantic search
- **RESTful APIs**: Clean FastAPI-based API endpoints
- **No Authentication Required**: Simplified setup for internal use
- **Multi-format Support**: Supports .txt, .pdf, .docx, and .md files

## Tech Stack

- **Backend Framework**: FastAPI
- **LLM**: Google Gemini (gemini-pro) - Free tier
- **Vector Database**: Pinecone (Serverless)
- **Embeddings**: Google Generative AI Embeddings
- **RAG Framework**: LangChain
- **Database**: SQLite (async with aiosqlite)
- **Text Processing**: RecursiveCharacterTextSplitter

## Architecture

```
┌─────────────┐
│  Frontend   │
│ (Not impl.) │
└──────┬──────┘
       │
       │ HTTP Requests (session_id)
       │
┌──────▼──────────────────────────────────┐
│         FastAPI Backend                  │
│                                          │
│  ┌────────────┐      ┌──────────────┐  │
│  │ Documents  │      │     Chat     │  │
│  │    API     │      │     API      │  │
│  └─────┬──────┘      └──────┬───────┘  │
│        │                    │           │
│  ┌─────▼──────┐      ┌──────▼────────┐ │
│  │ Document   │      │  RAG Service  │ │
│  │  Service   │      │  (LangChain)  │ │
│  └─────┬──────┘      └──────┬────────┘ │
│        │                    │           │
│  ┌─────▼─────────┐   ┌──────▼────────┐ │
│  │   Pinecone    │   │ Google Gemini │ │
│  │ Vector Store  │   │      LLM      │ │
│  └───────────────┘   └───────────────┘ │
│                                          │
│  ┌──────────────────────────────────┐  │
│  │      SQLite Database             │  │
│  │ - Chat History                   │  │
│  │ - Document Metadata              │  │
│  └──────────────────────────────────┘  │
└──────────────────────────────────────────┘
```

## Prerequisites

1. **Python 3.9+**
2. **Google Gemini API Key** (Free tier available)
   - Get it from: https://makersuite.google.com/app/apikey
3. **Pinecone Account** (Free tier available)
   - Sign up at: https://www.pinecone.io/
   - Create a serverless index or use the auto-creation feature

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd enkash-chatbot
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# On Linux/Mac
source venv/bin/activate

# On Windows
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory:

```bash
cp .env.example .env
```

Edit `.env` and add your credentials:

```env
# Google Gemini API Configuration
GOOGLE_API_KEY=your_google_gemini_api_key_here

# Pinecone Configuration
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_ENVIRONMENT=gcp-starter
PINECONE_INDEX_NAME=enkash-docs

# Application Configuration
APP_NAME=Enkash API Documentation Chatbot
APP_VERSION=1.0.0
DEBUG=True

# Database
DATABASE_URL=sqlite+aiosqlite:///./enkash_chatbot.db

# Server Configuration
HOST=0.0.0.0
PORT=8000

# Vector Store Configuration
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_RESULTS=5

# LLM Configuration
GEMINI_MODEL=gemini-pro
TEMPERATURE=0.7
MAX_TOKENS=2048
```

## Running the Application

### Start the Server

```bash
python main.py
```

Or use uvicorn directly:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The server will start at `http://localhost:8000`

### Access API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API Endpoints

### Document Management

#### 1. Upload Document

```bash
POST /api/v1/documents/upload
Content-Type: multipart/form-data

# Upload a file
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@sample_docs/enkash_api_docs.txt"
```

**Response:**
```json
{
  "document_id": "abc123...",
  "filename": "enkash_api_docs.txt",
  "file_type": ".txt",
  "chunk_count": 45,
  "message": "Document uploaded successfully with 45 chunks"
}
```

#### 2. List All Documents

```bash
GET /api/v1/documents

curl -X GET "http://localhost:8000/api/v1/documents"
```

**Response:**
```json
{
  "documents": [
    {
      "id": 1,
      "document_id": "abc123...",
      "filename": "enkash_api_docs.txt",
      "file_type": ".txt",
      "chunk_count": 45,
      "created_at": "2024-01-15T10:30:00"
    }
  ],
  "total": 1
}
```

#### 3. Delete Document

```bash
DELETE /api/v1/documents/{document_id}

curl -X DELETE "http://localhost:8000/api/v1/documents/abc123..."
```

**Response:**
```json
{
  "document_id": "abc123...",
  "message": "Document deleted successfully",
  "success": true
}
```

### Chat API

#### 1. Send Chat Message

```bash
POST /api/v1/chat
Content-Type: application/json

curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "user-session-123",
    "message": "How do I create a payment using Enkash API?"
  }'
```

**Response:**
```json
{
  "session_id": "user-session-123",
  "message": "How do I create a payment using Enkash API?",
  "response": "To create a payment using Enkash API, you need to make a POST request to `/api/v1/payments/create` endpoint...",
  "created_at": "2024-01-15T10:35:00"
}
```

#### 2. Get Chat History

```bash
GET /api/v1/chat/history/{session_id}

curl -X GET "http://localhost:8000/api/v1/chat/history/user-session-123"
```

**Response:**
```json
{
  "session_id": "user-session-123",
  "messages": [
    {
      "id": 1,
      "session_id": "user-session-123",
      "message": "How do I create a payment?",
      "response": "To create a payment...",
      "created_at": "2024-01-15T10:35:00"
    }
  ],
  "total": 1
}
```

#### 3. Clear Chat History

```bash
DELETE /api/v1/chat/history/{session_id}

curl -X DELETE "http://localhost:8000/api/v1/chat/history/user-session-123"
```

**Response:**
```json
{
  "message": "Chat history cleared for session user-session-123",
  "success": true
}
```

## Usage Example

### 1. Upload Documentation

First, upload the Enkash API documentation:

```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@sample_docs/enkash_api_docs.txt"
```

### 2. Start Chatting

Ask questions about the API:

```bash
# Question 1
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "user-123",
    "message": "What is the base URL for Enkash API?"
  }'

# Question 2 (with context from previous question)
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "user-123",
    "message": "How do I authenticate my requests?"
  }'
```

### 3. Frontend Integration

Your frontend should:

1. Generate a unique session ID when user opens the chatbot
2. Send this session ID with every chat request
3. Regenerate the session ID on page refresh for new conversations

```javascript
// Example frontend code
const sessionId = generateUUID(); // or use any unique ID

async function sendMessage(message) {
  const response = await fetch('http://localhost:8000/api/v1/chat', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      session_id: sessionId,
      message: message
    })
  });

  const data = await response.json();
  return data.response;
}
```

## Project Structure

```
enkash-chatbot/
├── app/
│   ├── __init__.py
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── documents.py      # Document management endpoints
│   │       └── chat.py            # Chat endpoints
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py              # Configuration management
│   │   └── database.py            # Database setup
│   ├── models/
│   │   ├── __init__.py
│   │   ├── chat.py                # Chat history model
│   │   └── document.py            # Document metadata model
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── chat.py                # Chat request/response schemas
│   │   └── document.py            # Document schemas
│   └── services/
│       ├── __init__.py
│       ├── pinecone_service.py    # Pinecone vector store service
│       ├── document_service.py    # Document processing service
│       └── rag_service.py         # RAG pipeline service
├── sample_docs/
│   └── enkash_api_docs.txt        # Sample API documentation
├── main.py                        # FastAPI application entry point
├── requirements.txt               # Python dependencies
├── .env.example                   # Example environment variables
├── .gitignore                     # Git ignore file
└── README.md                      # This file
```

## Adding More Documents

You can add more documentation files by uploading them through the API:

```bash
# Upload support FAQs
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@support_faqs.txt"

# Upload error codes documentation
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@error_codes.pdf"

# Upload integration guide
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@integration_guide.docx"
```

## Customization

### Adjust Chunk Size

Edit `.env` to change how documents are split:

```env
CHUNK_SIZE=1000        # Characters per chunk
CHUNK_OVERLAP=200      # Overlap between chunks
```

### Change Number of Retrieved Documents

```env
TOP_K_RESULTS=5        # Number of relevant chunks to retrieve
```

### Adjust LLM Parameters

```env
GEMINI_MODEL=gemini-pro
TEMPERATURE=0.7        # Lower = more focused, Higher = more creative
MAX_TOKENS=2048        # Maximum response length
```

### Custom Prompts

Edit `app/services/rag_service.py` to customize the system prompt:

```python
self.prompt_template = """Your custom prompt here..."""
```

## Troubleshooting

### Pinecone Connection Issues

If you get Pinecone connection errors:

1. Verify your `PINECONE_API_KEY` is correct
2. Check that `PINECONE_ENVIRONMENT` matches your Pinecone project
3. The application will auto-create the index if it doesn't exist

### Gemini API Errors

If you get Gemini API errors:

1. Verify your `GOOGLE_API_KEY` is valid
2. Check you haven't exceeded free tier limits
3. Ensure you're using the correct model name

### Database Issues

If database issues occur:

1. Delete `enkash_chatbot.db` file
2. Restart the application (database will be recreated)

## Performance Optimization

For production use:

1. **Use PostgreSQL instead of SQLite**:
   ```env
   DATABASE_URL=postgresql+asyncpg://user:password@localhost/enkash_chatbot
   ```

2. **Enable connection pooling**

3. **Add caching layer** (Redis) for frequently asked questions

4. **Use Pinecone's dedicated hosting** for better performance

## Security Considerations

For production deployment:

1. Add authentication/authorization
2. Implement rate limiting
3. Validate and sanitize file uploads
4. Use HTTPS
5. Set specific CORS origins
6. Add input validation and sanitization
7. Implement API key rotation
8. Add monitoring and logging

## License

MIT License

## Support

For issues or questions, please contact the development team.
