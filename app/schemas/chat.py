"""
Pydantic schemas for chat endpoints.
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class ChatRequest(BaseModel):
    """Request schema for chat endpoint."""

    session_id: str = Field(..., description="Unique session identifier from frontend")
    message: str = Field(..., min_length=1, description="User's question or message")


class ChatResponse(BaseModel):
    """Response schema for chat endpoint."""

    session_id: str
    message: str
    response: str
    created_at: datetime


class ChatHistoryItem(BaseModel):
    """Schema for a single chat history item."""

    id: int
    session_id: str
    message: str
    response: str
    created_at: datetime

    class Config:
        from_attributes = True


class ChatHistoryResponse(BaseModel):
    """Response schema for chat history."""

    session_id: str
    messages: List[ChatHistoryItem]
    total: int
