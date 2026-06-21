import uuid
from typing import List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from langchain_community.llms import Ollama
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate
from loguru import logger

from app.models.recruiter_chat_history import RecruiterChatHistory
from app.services.copilot.vector_store import vector_store_manager
from app.schemas.copilot_schema import CopilotResponse, CopilotSource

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

class CopilotService:
    def __init__(self, db: AsyncSession):
        self.db = db
        # We use Ollama through Langchain
        self.llm = Ollama(model=MODEL_NAME, base_url=OLLAMA_URL, temperature=0.2)
        
    async def load_chat_history(self, session_id: str) -> ConversationBufferMemory:
        """Loads previous conversation turns from the database into LangChain memory."""
        stmt = select(RecruiterChatHistory).where(RecruiterChatHistory.session_id == session_id).order_by(RecruiterChatHistory.timestamp)
        res = await self.db.execute(stmt)
        history_records = res.scalars().all()
        
        memory = ConversationBufferMemory(memory_key="chat_history", return_messages=False)
        for record in history_records:
            if record.message_role == "user":
                memory.chat_memory.add_user_message(record.message_content)
            elif record.message_role == "assistant":
                memory.chat_memory.add_ai_message(record.message_content)
                
        return memory

    async def save_chat_turn(self, recruiter_id: uuid.UUID, session_id: str, user_msg: str, ai_msg: str):
        """Saves the Q&A turn to the database."""
        user_record = RecruiterChatHistory(
            recruiter_id=recruiter_id,
            session_id=session_id,
            message_role="user",
            message_content=user_msg
        )
        ai_record = RecruiterChatHistory(
            recruiter_id=recruiter_id,
            session_id=session_id,
            message_role="assistant",
            message_content=ai_msg
        )
        self.db.add_all([user_record, ai_record])
        await self.db.commit()

    async def ask_question(self, recruiter_id: uuid.UUID, session_id: str, question: str) -> CopilotResponse:
        """Processes the recruiter's query using RAG over the candidate FAISS index."""
        logger.info(f"Processing Copilot query for session {session_id}")
        
        # 1. Ensure Vector Store is ready
        if not vector_store_manager.vector_store:
            await vector_store_manager.initialize_index(self.db)
            
        retriever = vector_store_manager.get_retriever()
        
        # 2. Load Memory
        memory = await self.load_chat_history(session_id)
        
        # 3. Create Custom Prompt
        prompt = PromptTemplate(
            template=PROMPT_TEMPLATE, input_variables=["context", "chat_history", "question"]
        )

        # 4. Build Conversational Retrieval Chain
        qa_chain = ConversationalRetrievalChain.from_llm(
            llm=self.llm,
            retriever=retriever,
            memory=memory,
            combine_docs_chain_kwargs={"prompt": prompt},
            return_source_documents=True
        )
        
        # 5. Execute Chain
        # Note: ConversationalRetrievalChain does not officially support pure async out of the box in older versions,
        # but invoke() handles it synchronously or we can use ainvoke if supported. 
        # Using synchronous invoke inside an async route might block event loop for large generation, 
        # but Ollama streaming or standard invoke is fine for demonstration.
        result = qa_chain.invoke({"question": question})
        
        answer = result["answer"]
        source_docs = result.get("source_documents", [])
        
        # 6. Format Sources
        sources = []
        for doc in source_docs:
            cand_id_str = doc.metadata.get("candidate_id")
            if cand_id_str and cand_id_str != "none":
                sources.append(CopilotSource(
                    candidate_id=uuid.UUID(cand_id_str),
                    relevance_score=1.0, # FAISS default retriever doesn't expose scores directly in standard wrapper
                    excerpt=doc.page_content[:200] + "..."
                ))
                
        # 7. Save to DB
        await self.save_chat_turn(recruiter_id, session_id, question, answer)
        
        return CopilotResponse(
            reply=answer,
            sources=sources
        )
