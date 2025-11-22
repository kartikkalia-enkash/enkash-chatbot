"""
Pinecone vector store service for managing document embeddings.
"""
from pinecone import Pinecone, ServerlessSpec
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document as LangChainDocument
from typing import List, Dict, Any, Optional
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)


class PineconeService:
    """Service for managing Pinecone vector store operations."""

    def __init__(self):
        """Initialize Pinecone service."""
        self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        self.index_name = settings.PINECONE_INDEX_NAME
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=settings.GOOGLE_API_KEY
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            length_function=len,
        )
        self._ensure_index_exists()

    def _ensure_index_exists(self):
        """Ensure Pinecone index exists, create if not."""
        try:
            # Get list of existing indexes (Pinecone v5 returns IndexList object)
            indexes = self.pc.list_indexes()
            existing_index_names = [index['name'] for index in indexes]

            if self.index_name not in existing_index_names:
                logger.info(f"Creating Pinecone index: {self.index_name}")
                self.pc.create_index(
                    name=self.index_name,
                    dimension=768,  # Google embedding-001 model dimension
                    metric="cosine",
                    spec=ServerlessSpec(
                        cloud="aws",
                        region="us-east-1"
                    )
                )
                logger.info(f"Index {self.index_name} created successfully")
            else:
                logger.info(f"Index {self.index_name} already exists")

        except Exception as e:
            logger.error(f"Error ensuring index exists: {str(e)}")
            raise

    def chunk_text(self, text: str) -> List[str]:
        """
        Split text into chunks.

        Args:
            text: Text to split

        Returns:
            List of text chunks
        """
        chunks = self.text_splitter.split_text(text)
        logger.info(f"Split text into {len(chunks)} chunks")
        return chunks

    async def add_documents(
        self,
        texts: List[str],
        metadatas: List[Dict[str, Any]],
        document_id: str
    ) -> int:
        """
        Add documents to Pinecone vector store.

        Args:
            texts: List of text chunks
            metadatas: List of metadata dicts for each chunk
            document_id: Unique document identifier

        Returns:
            Number of chunks added
        """
        try:
            # Create LangChain documents
            documents = [
                LangChainDocument(page_content=text, metadata=meta)
                for text, meta in zip(texts, metadatas)
            ]

            # Add to vector store
            vector_store = PineconeVectorStore(
                index_name=self.index_name,
                embedding=self.embeddings,
                pinecone_api_key=settings.PINECONE_API_KEY
            )

            # Add documents with specific IDs
            ids = [f"{document_id}_{i}" for i in range(len(documents))]
            vector_store.add_documents(documents=documents, ids=ids)

            logger.info(f"Added {len(documents)} chunks for document {document_id}")
            return len(documents)

        except Exception as e:
            logger.error(f"Error adding documents to Pinecone: {str(e)}")
            raise

    async def similarity_search(
        self,
        query: str,
        k: int = None
    ) -> List[LangChainDocument]:
        """
        Perform similarity search in vector store.

        Args:
            query: Search query
            k: Number of results to return

        Returns:
            List of relevant documents
        """
        try:
            if k is None:
                k = settings.TOP_K_RESULTS

            vector_store = PineconeVectorStore(
                index_name=self.index_name,
                embedding=self.embeddings,
                pinecone_api_key=settings.PINECONE_API_KEY
            )

            results = vector_store.similarity_search(query, k=k)
            logger.info(f"Found {len(results)} similar documents for query")
            return results

        except Exception as e:
            logger.error(f"Error performing similarity search: {str(e)}")
            raise

    async def delete_document(self, document_id: str) -> bool:
        """
        Delete all chunks of a document from Pinecone.

        Args:
            document_id: Document identifier

        Returns:
            True if successful
        """
        try:
            index = self.pc.Index(self.index_name)

            # Delete all vectors with this document_id prefix
            # First, we need to query to get all IDs
            # Note: This is a simplified approach. For production, you might want to store IDs separately
            index.delete(filter={"document_id": {"$eq": document_id}})

            logger.info(f"Deleted document {document_id} from Pinecone")
            return True

        except Exception as e:
            logger.error(f"Error deleting document from Pinecone: {str(e)}")
            raise

    def get_vector_store(self) -> PineconeVectorStore:
        """
        Get PineconeVectorStore instance for use in chains.

        Returns:
            PineconeVectorStore instance
        """
        return PineconeVectorStore(
            index_name=self.index_name,
            embedding=self.embeddings,
            pinecone_api_key=settings.PINECONE_API_KEY
        )


# Singleton instance
pinecone_service = PineconeService()
