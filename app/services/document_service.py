"""
Document processing service for handling file uploads and text extraction.
"""
import os
import uuid
from typing import Dict, List, Any
from pathlib import Path
import logging
from pypdf import PdfReader
from docx import Document as DocxDocument

logger = logging.getLogger(__name__)


class DocumentService:
    """Service for processing and extracting text from documents."""

    SUPPORTED_EXTENSIONS = {'.txt', '.pdf', '.docx', '.md'}

    @staticmethod
    def generate_document_id() -> str:
        """
        Generate unique document ID.

        Returns:
            Unique document ID
        """
        return str(uuid.uuid4())

    @staticmethod
    def get_file_extension(filename: str) -> str:
        """
        Get file extension from filename.

        Args:
            filename: Name of the file

        Returns:
            File extension (e.g., '.pdf')
        """
        return Path(filename).suffix.lower()

    @staticmethod
    def is_supported_file(filename: str) -> bool:
        """
        Check if file type is supported.

        Args:
            filename: Name of the file

        Returns:
            True if file type is supported
        """
        ext = DocumentService.get_file_extension(filename)
        return ext in DocumentService.SUPPORTED_EXTENSIONS

    @staticmethod
    async def extract_text_from_file(file_path: str, file_type: str) -> str:
        """
        Extract text from uploaded file.

        Args:
            file_path: Path to the file
            file_type: Type of file (extension)

        Returns:
            Extracted text content

        Raises:
            ValueError: If file type is not supported
        """
        try:
            if file_type == '.txt' or file_type == '.md':
                return DocumentService._extract_text_from_txt(file_path)
            elif file_type == '.pdf':
                return DocumentService._extract_text_from_pdf(file_path)
            elif file_type == '.docx':
                return DocumentService._extract_text_from_docx(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_type}")

        except Exception as e:
            logger.error(f"Error extracting text from file: {str(e)}")
            raise

    @staticmethod
    def _extract_text_from_txt(file_path: str) -> str:
        """Extract text from TXT/MD file."""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()

    @staticmethod
    def _extract_text_from_pdf(file_path: str) -> str:
        """Extract text from PDF file."""
        reader = PdfReader(file_path)
        text_parts = []

        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)

        return '\n\n'.join(text_parts)

    @staticmethod
    def _extract_text_from_docx(file_path: str) -> str:
        """Extract text from DOCX file."""
        doc = DocxDocument(file_path)
        text_parts = []

        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)

        return '\n\n'.join(text_parts)

    @staticmethod
    def prepare_metadata(
        document_id: str,
        filename: str,
        file_type: str,
        chunk_index: int
    ) -> Dict[str, Any]:
        """
        Prepare metadata for a document chunk.

        Args:
            document_id: Unique document identifier
            filename: Original filename
            file_type: File type/extension
            chunk_index: Index of the chunk

        Returns:
            Metadata dictionary
        """
        return {
            "document_id": document_id,
            "filename": filename,
            "file_type": file_type,
            "chunk_index": chunk_index
        }


# Singleton instance
document_service = DocumentService()
