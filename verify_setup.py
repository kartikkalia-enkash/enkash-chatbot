#!/usr/bin/env python
"""
Quick verification script to check if all imports work correctly.
"""
import sys

def test_imports():
    """Test if all critical imports work."""
    errors = []

    # Test core imports
    try:
        from app.core.config import settings
        print("✓ Config imports OK")
    except Exception as e:
        errors.append(f"Config import error: {e}")
        print(f"✗ Config import error: {e}")

    # Test Pinecone service
    try:
        # We can't actually initialize without API keys, but we can check imports
        import pinecone
        from pinecone import Pinecone, ServerlessSpec
        from langchain_pinecone import PineconeVectorStore
        print("✓ Pinecone imports OK")
    except Exception as e:
        errors.append(f"Pinecone import error: {e}")
        print(f"✗ Pinecone import error: {e}")

    # Test LangChain imports
    try:
        from langchain.chains import create_retrieval_chain
        from langchain.chains.combine_documents import create_stuff_documents_chain
        from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
        from langchain_core.messages import HumanMessage, AIMessage
        print("✓ LangChain imports OK")
    except Exception as e:
        errors.append(f"LangChain import error: {e}")
        print(f"✗ LangChain import error: {e}")

    # Test Google Gemini imports
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
        import google.generativeai
        print("✓ Google Gemini imports OK")
    except Exception as e:
        errors.append(f"Google Gemini import error: {e}")
        print(f"✗ Google Gemini import error: {e}")

    # Test FastAPI imports
    try:
        from fastapi import FastAPI
        import uvicorn
        print("✓ FastAPI imports OK")
    except Exception as e:
        errors.append(f"FastAPI import error: {e}")
        print(f"✗ FastAPI import error: {e}")

    # Test database imports
    try:
        from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
        import aiosqlite
        print("✓ Database imports OK")
    except Exception as e:
        errors.append(f"Database import error: {e}")
        print(f"✗ Database import error: {e}")

    # Test document processing imports
    try:
        from pypdf import PdfReader
        from docx import Document
        print("✓ Document processing imports OK")
    except Exception as e:
        errors.append(f"Document processing import error: {e}")
        print(f"✗ Document processing import error: {e}")

    if errors:
        print("\n❌ Some imports failed:")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("\n✅ All imports successful!")
        return True

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)
