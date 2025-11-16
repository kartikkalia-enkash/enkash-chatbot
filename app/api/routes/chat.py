"""
API routes for chat functionality.
"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import logging
from datetime import datetime

from app.core.database import get_db
from app.models.chat import ChatMessage
from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
    ChatHistoryResponse,
    ChatHistoryItem
)
from app.services.rag_service import rag_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Chat endpoint with session management and context.

    Args:
        request: Chat request with session_id and message
        db: Database session

    Returns:
        Chat response with answer
    """
    try:
        # Get chat history for this session from database
        result = await db.execute(
            select(ChatMessage)
            .where(ChatMessage.session_id == request.session_id)
            .order_by(ChatMessage.created_at.asc())
        )
        chat_history = result.scalars().all()

        # Convert to list of tuples for RAG service
        history_tuples = [
            (msg.message, msg.response)
            for msg in chat_history
        ]

        # Get answer from RAG service
        answer = await rag_service.get_answer(
            question=request.message,
            session_id=request.session_id,
            chat_history=history_tuples if history_tuples else None
        )

        # Save to database
        chat_message = ChatMessage(
            session_id=request.session_id,
            message=request.message,
            response=answer,
            created_at=datetime.utcnow()
        )
        db.add(chat_message)
        await db.commit()
        await db.refresh(chat_message)

        logger.info(f"Chat response generated for session: {request.session_id}")

        return ChatResponse(
            session_id=request.session_id,
            message=request.message,
            response=answer,
            created_at=chat_message.created_at
        )

    except Exception as e:
        logger.error(f"Error processing chat request: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing chat request: {str(e)}"
        )


@router.get("/history/{session_id}", response_model=ChatHistoryResponse)
async def get_chat_history(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get chat history for a session.

    Args:
        session_id: Session identifier
        db: Database session

    Returns:
        Chat history for the session
    """
    try:
        result = await db.execute(
            select(ChatMessage)
            .where(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at.asc())
        )
        messages = result.scalars().all()

        history_items = [
            ChatHistoryItem(
                id=msg.id,
                session_id=msg.session_id,
                message=msg.message,
                response=msg.response,
                created_at=msg.created_at
            )
            for msg in messages
        ]

        return ChatHistoryResponse(
            session_id=session_id,
            messages=history_items,
            total=len(history_items)
        )

    except Exception as e:
        logger.error(f"Error fetching chat history: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching chat history: {str(e)}"
        )


@router.delete("/history/{session_id}")
async def clear_chat_history(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Clear chat history for a session.

    Args:
        session_id: Session identifier
        db: Database session

    Returns:
        Confirmation message
    """
    try:
        # Delete from database
        from sqlalchemy import delete
        await db.execute(
            delete(ChatMessage).where(ChatMessage.session_id == session_id)
        )
        await db.commit()

        # Clear in-memory session
        rag_service.clear_session_memory(session_id)

        logger.info(f"Cleared chat history for session: {session_id}")

        return {
            "message": f"Chat history cleared for session {session_id}",
            "success": True
        }

    except Exception as e:
        logger.error(f"Error clearing chat history: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error clearing chat history: {str(e)}"
        )
