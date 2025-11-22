# Version Updates

## Latest Update - January 2025

### Updated Dependencies to Latest Stable Versions

All packages have been updated to their latest stable versions to ensure compatibility and access to the newest features.

#### Key Updates:

**FastAPI & Server**
- FastAPI: 0.109.2 → 0.115.5
- Uvicorn: 0.27.1 → 0.32.1
- Pydantic: 2.6.1 → 2.10.3

**LangChain**
- LangChain: 0.1.6 → 0.3.13
- LangChain Community: 0.0.20 → 0.3.13
- LangChain Google GenAI: 0.0.7 → 2.0.8
- LangChain Pinecone: 0.0.1 → 0.2.0

**Vector Store**
- Pinecone: pinecone-client 3.0.3 → pinecone 5.4.2 (Note: package name changed)

**Google Gemini**
- Google Generative AI: 0.3.2 → 0.8.3

**Database**
- SQLAlchemy: 2.0.25 → 2.0.36
- aiosqlite: 0.19.0 → 0.20.0

**Text Processing**
- PyPDF: 4.0.1 → 5.1.0
- python-docx: 1.1.0 → 1.1.2
- tiktoken: 0.5.2 → 0.8.0

### Code Changes

#### 1. Pinecone Service (`app/services/pinecone_service.py`)

**Updated index listing** to work with Pinecone v5 API:
```python
# Old (v3):
existing_indexes = [index.name for index in self.pc.list_indexes()]

# New (v5):
indexes = self.pc.list_indexes()
existing_index_names = [index['name'] for index in indexes]
```

#### 2. RAG Service (`app/services/rag_service.py`)

**Migrated from deprecated ConversationalRetrievalChain to modern LangChain approach:**

**Old approach (LangChain 0.1.x):**
```python
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory

qa_chain = ConversationalRetrievalChain.from_llm(
    llm=self.llm,
    retriever=vector_store.as_retriever(),
    memory=memory,
    ...
)
```

**New approach (LangChain 0.3.x):**
```python
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage

# Using modern chat prompts
prompt = ChatPromptTemplate.from_messages([
    ("system", "..."),
    MessagesPlaceholder(variable_name="chat_history", optional=True),
    ("human", "{input}"),
    ...
])

# Create chains
document_chain = create_stuff_documents_chain(llm, prompt)
retrieval_chain = create_retrieval_chain(retriever, document_chain)

# Invoke with chat history
result = retrieval_chain.invoke({
    "input": question,
    "chat_history": session_messages
})
```

**Benefits of new approach:**
- Uses LangChain Expression Language (LCEL) for better composability
- More flexible and maintainable
- Better support for streaming (future enhancement)
- Aligns with LangChain's modern patterns

### Installation

The installation process remains the same:

```bash
pip install -r requirements.txt
```

All packages are pinned to specific versions for reproducibility.

### Backward Compatibility

These updates maintain full backward compatibility with the existing API endpoints. No changes required in:
- API endpoints
- Request/response formats
- Frontend integration
- Database schema
- Configuration files

### Testing

A new verification script has been added to test all imports:

```bash
python verify_setup.py
```

This will verify that all dependencies are correctly installed.

### Breaking Changes

None. All changes are internal and maintain the same external API.

### Troubleshooting

If you encounter issues after updating:

1. **Delete virtual environment and reinstall:**
   ```bash
   rm -rf venv
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```

2. **Clear Python cache:**
   ```bash
   find . -type d -name __pycache__ -exec rm -rf {} +
   find . -type f -name "*.pyc" -delete
   ```

3. **Verify installation:**
   ```bash
   python verify_setup.py
   ```

### What's Next

Future enhancements with these new versions:
- Streaming responses (LangChain 0.3 has better streaming support)
- Better error handling with improved Pydantic validation
- Performance improvements from updated FastAPI
- Enhanced embedding models with latest Google GenAI SDK
