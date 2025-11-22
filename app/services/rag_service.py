"""
RAG (Retrieval Augmented Generation) service for chatbot functionality.
"""
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from typing import Dict, List, Tuple
import logging
from app.core.config import settings
from app.services.pinecone_service import pinecone_service

logger = logging.getLogger(__name__)


class RAGService:
    """Service for handling RAG-based conversations."""

    def __init__(self):
        """Initialize RAG service."""
        self.llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=settings.TEMPERATURE,
            max_output_tokens=settings.MAX_TOKENS
        )

        # Custom prompt template for Enkash API documentation using ChatPromptTemplate
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a helpful AI assistant for Enkash Payment Gateway API documentation.
Your role is to help developers understand and implement Enkash APIs by providing accurate, clear, and detailed answers.

Use the following pieces of context from the Enkash API documentation to answer the user's question.
If you don't find the answer in the context, say so honestly - don't make up information.

Be specific, provide code examples if relevant, and reference API endpoints when applicable."""),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            ("system", "Context from documentation:\n{context}")
        ])

        # Session chat histories (in-memory storage for session context)
        self.session_histories: Dict[str, List] = {}

    def _get_or_create_history(self, session_id: str) -> List:
        """
        Get or create chat history for a session.

        Args:
            session_id: Session identifier

        Returns:
            List of chat messages for the session
        """
        if session_id not in self.session_histories:
            self.session_histories[session_id] = []
            logger.info(f"Created new history for session: {session_id}")

        return self.session_histories[session_id]

    def clear_session_memory(self, session_id: str):
        """
        Clear conversation memory for a session.

        Args:
            session_id: Session identifier
        """
        if session_id in self.session_histories:
            del self.session_histories[session_id]
            logger.info(f"Cleared history for session: {session_id}")

    async def get_answer(
        self,
        question: str,
        session_id: str,
        chat_history: List[Tuple[str, str]] = None
    ) -> str:
        """
        Get answer for a question using RAG.

        Args:
            question: User's question
            session_id: Session identifier for context
            chat_history: Optional chat history from database

        Returns:
            Generated answer
        """
        try:
            # Get or create history for session
            session_messages = self._get_or_create_history(session_id)

            # If chat history is provided from DB, populate session history
            if chat_history and len(session_messages) == 0:
                for user_msg, bot_msg in chat_history:
                    session_messages.append(HumanMessage(content=user_msg))
                    session_messages.append(AIMessage(content=bot_msg))

            # Get vector store
            vector_store = pinecone_service.get_vector_store()

            # Create document chain
            document_chain = create_stuff_documents_chain(self.llm, self.prompt)

            # Create retrieval chain
            retrieval_chain = create_retrieval_chain(
                vector_store.as_retriever(search_kwargs={"k": settings.TOP_K_RESULTS}),
                document_chain
            )

            # Get answer with chat history
            result = retrieval_chain.invoke({
                "input": question,
                "chat_history": session_messages
            })

            answer = result["answer"]

            # Update session history
            session_messages.append(HumanMessage(content=question))
            session_messages.append(AIMessage(content=answer))

            logger.info(f"Generated answer for session {session_id}")
            return answer

        except Exception as e:
            logger.error(f"Error generating answer: {str(e)}")
            raise

    async def get_answer_without_context(self, question: str) -> str:
        """
        Get answer without conversation context (for testing).

        Args:
            question: User's question

        Returns:
            Generated answer
        """
        try:
            # Perform similarity search
            relevant_docs = await pinecone_service.similarity_search(
                question,
                k=settings.TOP_K_RESULTS
            )

            # Prepare context
            context = "\n\n".join([doc.page_content for doc in relevant_docs])

            # Create prompt
            prompt_text = f"""You are a helpful AI assistant for Enkash Payment Gateway API documentation.
Use the following context to answer the question. If you don't find the answer, say so honestly.

Context:
{context}

Question: {question}

Answer:"""

            # Get response from LLM
            response = await self.llm.ainvoke(prompt_text)
            answer = response.content

            return answer

        except Exception as e:
            logger.error(f"Error generating answer without context: {str(e)}")
            raise


# Singleton instance
rag_service = RAGService()
