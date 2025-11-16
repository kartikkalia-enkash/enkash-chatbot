"""
API routes for document management.
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from typing import List
import os
import tempfile
import logging

from app.core.database import get_db
from app.models.document import Document
from app.schemas.document import (
    DocumentUploadResponse,
    DocumentListResponse,
    DocumentDeleteResponse,
    DocumentInfo
)
from app.services.document_service import document_service
from app.services.pinecone_service import pinecone_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload and process a document.

    Args:
        file: Uploaded file
        db: Database session

    Returns:
        Document upload response with metadata
    """
    try:
        # Validate file type
        if not document_service.is_supported_file(file.filename):
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file type. Supported types: {', '.join(document_service.SUPPORTED_EXTENSIONS)}"
            )

        # Generate document ID
        document_id = document_service.generate_document_id()
        file_type = document_service.get_file_extension(file.filename)

        # Save file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_type) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name

        try:
            # Extract text from file
            text = await document_service.extract_text_from_file(tmp_file_path, file_type)

            if not text.strip():
                raise HTTPException(
                    status_code=400,
                    detail="No text content found in the file"
                )

            # Chunk the text
            chunks = pinecone_service.chunk_text(text)

            # Prepare metadata for each chunk
            metadatas = [
                document_service.prepare_metadata(
                    document_id=document_id,
                    filename=file.filename,
                    file_type=file_type,
                    chunk_index=i
                )
                for i in range(len(chunks))
            ]

            # Add to Pinecone
            chunk_count = await pinecone_service.add_documents(
                texts=chunks,
                metadatas=metadatas,
                document_id=document_id
            )

            # Save to database
            db_document = Document(
                document_id=document_id,
                filename=file.filename,
                file_type=file_type,
                chunk_count=chunk_count
            )
            db.add(db_document)
            await db.commit()

            logger.info(f"Successfully uploaded document: {file.filename} ({chunk_count} chunks)")

            return DocumentUploadResponse(
                document_id=document_id,
                filename=file.filename,
                file_type=file_type,
                chunk_count=chunk_count,
                message=f"Document uploaded successfully with {chunk_count} chunks"
            )

        finally:
            # Clean up temporary file
            if os.path.exists(tmp_file_path):
                os.remove(tmp_file_path)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading document: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error uploading document: {str(e)}")


@router.get("", response_model=DocumentListResponse)
async def list_documents(db: AsyncSession = Depends(get_db)):
    """
    Get list of all uploaded documents.

    Args:
        db: Database session

    Returns:
        List of documents with metadata
    """
    try:
        result = await db.execute(select(Document).order_by(Document.created_at.desc()))
        documents = result.scalars().all()

        document_infos = [
            DocumentInfo(
                id=doc.id,
                document_id=doc.document_id,
                filename=doc.filename,
                file_type=doc.file_type,
                chunk_count=doc.chunk_count,
                created_at=doc.created_at
            )
            for doc in documents
        ]

        return DocumentListResponse(
            documents=document_infos,
            total=len(document_infos)
        )

    except Exception as e:
        logger.error(f"Error listing documents: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error listing documents: {str(e)}")


@router.delete("/{document_id}", response_model=DocumentDeleteResponse)
async def delete_document(
    document_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a document and its embeddings.

    Args:
        document_id: Unique document identifier
        db: Database session

    Returns:
        Deletion confirmation
    """
    try:
        # Check if document exists
        result = await db.execute(
            select(Document).where(Document.document_id == document_id)
        )
        document = result.scalar_one_or_none()

        if not document:
            raise HTTPException(status_code=404, detail="Document not found")

        # Delete from Pinecone
        await pinecone_service.delete_document(document_id)

        # Delete from database
        await db.execute(
            delete(Document).where(Document.document_id == document_id)
        )
        await db.commit()

        logger.info(f"Successfully deleted document: {document_id}")

        return DocumentDeleteResponse(
            document_id=document_id,
            message="Document deleted successfully",
            success=True
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")
