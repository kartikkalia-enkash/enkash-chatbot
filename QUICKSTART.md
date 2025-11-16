# Quick Start Guide

Get your Enkash API Documentation Chatbot running in 5 minutes!

## Prerequisites

- Python 3.9 or higher
- Google Gemini API key (free)
- Pinecone API key (free)

## Step 1: Get API Keys

### Google Gemini API Key (Free)

1. Visit: https://makersuite.google.com/app/apikey
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy your API key

### Pinecone API Key (Free)

1. Visit: https://www.pinecone.io/
2. Sign up for a free account
3. Create a new project
4. Copy your API key from the dashboard
5. Note your environment (e.g., "gcp-starter")

## Step 2: Setup Environment

```bash
# Clone or navigate to the repository
cd enkash-chatbot

# Copy environment template
cp .env.example .env

# Edit .env and add your API keys
nano .env  # or use any text editor
```

Update these lines in `.env`:
```env
GOOGLE_API_KEY=your_google_gemini_api_key_here
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_ENVIRONMENT=gcp-starter  # or your environment
```

## Step 3: Install and Run

### On Linux/Mac:

```bash
# Make run script executable (first time only)
chmod +x run.sh

# Run the application
./run.sh
```

### On Windows:

```cmd
run.bat
```

### Manual Installation:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

## Step 4: Upload Documentation

The application will start at `http://localhost:8000`

Upload the sample documentation:

```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@sample_docs/enkash_api_docs.txt"
```

Or use the Swagger UI at: http://localhost:8000/docs

## Step 5: Start Chatting

```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "my-session-123",
    "message": "What is the base URL for Enkash API?"
  }'
```

## Testing

Run the automated test script:

```bash
./test_api.sh
```

This will:
1. Check server health
2. Upload sample documentation
3. Test chat functionality
4. Test session management
5. Test chat history

## What's Next?

1. **Customize**: Edit prompts in `app/services/rag_service.py`
2. **Add More Docs**: Upload additional documentation files
3. **Integrate Frontend**: Use the API endpoints in your frontend
4. **Monitor**: Check logs in the console for debugging

## Troubleshooting

### "Module not found" errors

```bash
pip install -r requirements.txt
```

### Pinecone connection issues

- Verify `PINECONE_API_KEY` is correct
- Check `PINECONE_ENVIRONMENT` matches your Pinecone dashboard
- The index will be auto-created on first run

### Gemini API errors

- Verify `GOOGLE_API_KEY` is correct
- Check you haven't exceeded rate limits (rare on free tier)

### Port already in use

Change the port in `.env`:
```env
PORT=8001
```

## API Endpoints

All endpoints are documented at: http://localhost:8000/docs

Quick reference:
- `POST /api/v1/documents/upload` - Upload docs
- `GET /api/v1/documents` - List all docs
- `DELETE /api/v1/documents/{id}` - Delete doc
- `POST /api/v1/chat` - Send chat message
- `GET /api/v1/chat/history/{session_id}` - Get history
- `DELETE /api/v1/chat/history/{session_id}` - Clear history

## Support

For detailed documentation, see [README.md](README.md)
