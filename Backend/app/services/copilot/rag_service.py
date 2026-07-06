import uuid
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from loguru import logger

from app.models.recruiter_chat_history import RecruiterChatHistory
from app.schemas.copilot_schema import CopilotResponse, CopilotSource

# ---------------------------------------------------------------------------
# Optional LangChain imports — use try/except so the server starts even if
# Ollama or FAISS are not installed in the current environment.
# ---------------------------------------------------------------------------
try:
    from langchain_community.llms import Ollama
    from langchain_core.prompts import PromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    from app.services.copilot.vector_store import vector_store_manager
    langchain_available = True
except (ImportError, ModuleNotFoundError) as e:
    langchain_available = False
    logger.warning(f"LangChain/FAISS not available — Copilot is disabled: {e}")

OLLAMA_URL = "http://localhost:11434"
MODEL_NAME = "llama3"

# We define a custom prompt to instruct the AI to act as a Copilot
PROMPT_TEMPLATE = """You are an expert AI Recruiter Copilot. Your job is to assist recruiters in finding the best candidates from the provided database context.
Answer the recruiter's question accurately using ONLY the provided context. Do not invent candidate information.

Context:
{context}

Chat History:
{chat_history}

Question: {question}

Helpful Answer:"""


def _format_docs(docs) -> str:
    """Format retrieved documents into a context string."""
    return "\n\n".join(doc.page_content for doc in docs)


class CopilotService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _load_chat_history_str(self, session_id: str) -> str:
        """Loads previous conversation turns from the database as a plain string."""
        stmt = (
            select(RecruiterChatHistory)
            .where(RecruiterChatHistory.session_id == session_id)
            .order_by(RecruiterChatHistory.timestamp)
        )
        res = await self.db.execute(stmt)
        history_records = res.scalars().all()

        lines: List[str] = []
        for record in history_records:
            role = "Human" if record.message_role == "user" else "AI"
            lines.append(f"{role}: {record.message_content}")

        return "\n".join(lines)

    async def save_chat_turn(
        self, recruiter_id: uuid.UUID, session_id: str, user_msg: str, ai_msg: str
    ):
        """Saves the Q&A turn to the database."""
        user_record = RecruiterChatHistory(
            recruiter_id=recruiter_id,
            session_id=session_id,
            message_role="user",
            message_content=user_msg,
        )
        ai_record = RecruiterChatHistory(
            recruiter_id=recruiter_id,
            session_id=session_id,
            message_role="assistant",
            message_content=ai_msg,
        )
        self.db.add_all([user_record, ai_record])
        await self.db.commit()

    async def ask_question(
        self, recruiter_id: uuid.UUID, session_id: str, question: str
    ) -> CopilotResponse:
        """Processes the recruiter's query using RAG over the candidate FAISS index."""
        if not langchain_available:
            return CopilotResponse(
                reply="The AI Copilot is currently unavailable. Please ensure Ollama and the required LangChain packages are installed.",
                sources=[],
            )

        logger.info(f"Processing Copilot query for session {session_id}")

        # 1. Ensure Vector Store is ready
        if not vector_store_manager.vector_store:
            await vector_store_manager.initialize_index(self.db)

        retriever = vector_store_manager.get_retriever()

        # 2. Load chat history as a plain string
        chat_history_str = await self._load_chat_history_str(session_id)

        # 3. Retrieve relevant documents for source attribution
        relevant_docs = retriever.invoke(question)

        # 4. Build the LCEL chain using modern langchain_core API
        llm = Ollama(model=MODEL_NAME, base_url=OLLAMA_URL, temperature=0.2)
        prompt = PromptTemplate(
            template=PROMPT_TEMPLATE,
            input_variables=["context", "chat_history", "question"],
        )
        chain = (
            {
                "context": lambda inputs: _format_docs(
                    retriever.invoke(inputs["question"])
                ),
                "chat_history": lambda inputs: inputs["chat_history"],
                "question": lambda inputs: inputs["question"],
            }
            | prompt
            | llm
            | StrOutputParser()
        )

        # 5. Execute Chain
        try:
            answer = chain.invoke(
                {"question": question, "chat_history": chat_history_str}
            )
        except Exception as e:
            logger.error(f"Copilot LLM invocation failed: {e}")
            answer = f"I encountered an error while generating a response. Please ensure Ollama is running locally with the '{MODEL_NAME}' model."

        # 6. Format Sources
        sources: List[CopilotSource] = []
        for doc in relevant_docs:
            cand_id_str = doc.metadata.get("candidate_id")
            if cand_id_str and cand_id_str != "none":
                try:
                    sources.append(
                        CopilotSource(
                            candidate_id=uuid.UUID(cand_id_str),
                            relevance_score=1.0,
                            excerpt=doc.page_content[:200] + "...",
                        )
                    )
                except (ValueError, AttributeError):
                    pass

        # 7. Save to DB
        await self.save_chat_turn(recruiter_id, session_id, question, answer)

        return CopilotResponse(reply=answer, sources=sources)
