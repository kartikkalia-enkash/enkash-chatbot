"""
Pydantic schemas for document endpoints.
"""
from pydantic import BaseModel, Field
from typing import List
from datetime import datetime


class DocumentUploadResponse(BaseModel):
    """Response schema for document upload."""

    document_id: str
    filename: str
    file_type: str
    chunk_count: int
    message: str


class DocumentInfo(BaseModel):
    """Schema for document information."""

    id: int
    document_id: str
    filename: str
    file_type: str
    chunk_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    """Response schema for listing documents."""

    documents: List[DocumentInfo]
    total: int


class DocumentDeleteResponse(BaseModel):
    """Response schema for document deletion."""

    document_id: str
    message: str
    success: bool
