"""
RAG (Retrieval Augmented Generation) service for chatbot functionality.
"""
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate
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

        # Custom prompt template for Enkash API documentation
        self.prompt_template = """You are a helpful AI assistant for Enkash Payment Gateway API documentation.
Your role is to help developers understand and implement Enkash APIs by providing accurate, clear, and detailed answers.

Use the following pieces of context from the Enkash API documentation to answer the user's question.
If you don't find the answer in the context, say so honestly - don't make up information.

Context from documentation:
{context}

Chat History:
{chat_history}

User Question: {question}

Helpful Answer (be specific, provide code examples if relevant, and reference API endpoints when applicable):"""

        self.prompt = PromptTemplate(
            template=self.prompt_template,
            input_variables=["context", "chat_history", "question"]
        )

        # Session memories (in-memory storage for session context)
        self.session_memories: Dict[str, ConversationBufferMemory] = {}

    def _get_or_create_memory(self, session_id: str) -> ConversationBufferMemory:
        """
        Get or create conversation memory for a session.

        Args:
            session_id: Session identifier

        Returns:
            ConversationBufferMemory for the session
        """
        if session_id not in self.session_memories:
            self.session_memories[session_id] = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True,
                output_key="answer"
            )
            logger.info(f"Created new memory for session: {session_id}")

        return self.session_memories[session_id]

    def clear_session_memory(self, session_id: str):
        """
        Clear conversation memory for a session.

        Args:
            session_id: Session identifier
        """
        if session_id in self.session_memories:
            del self.session_memories[session_id]
            logger.info(f"Cleared memory for session: {session_id}")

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
            # Get or create memory for session
            memory = self._get_or_create_memory(session_id)

            # If chat history is provided from DB, populate memory
            if chat_history and len(memory.chat_memory.messages) == 0:
                for user_msg, bot_msg in chat_history:
                    memory.chat_memory.add_user_message(user_msg)
                    memory.chat_memory.add_ai_message(bot_msg)

            # Get vector store
            vector_store = pinecone_service.get_vector_store()

            # Create conversational chain
            qa_chain = ConversationalRetrievalChain.from_llm(
                llm=self.llm,
                retriever=vector_store.as_retriever(
                    search_kwargs={"k": settings.TOP_K_RESULTS}
                ),
                memory=memory,
                combine_docs_chain_kwargs={"prompt": self.prompt},
                return_source_documents=True,
                verbose=settings.DEBUG
            )

            # Get answer
            result = qa_chain({"question": question})
            answer = result["answer"]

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
