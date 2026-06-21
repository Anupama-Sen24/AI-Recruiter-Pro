import uuid
from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.api.dependencies import get_current_active_user, get_db
from app.models.user import User
from app.schemas.copilot_schema import CopilotQuery, CopilotResponse, ChatHistoryMessage
from app.services.copilot.rag_service import CopilotService
from app.models.recruiter_chat_history import RecruiterChatHistory
from sqlalchemy.future import select

router = APIRouter()

@router.post(
    "/chat",
    response_model=CopilotResponse,
    status_code=status.HTTP_200_OK,
    summary="Ask Copilot a question",
)
async def chat_with_copilot(
    query: CopilotQuery,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Interact with the Recruiter Copilot.
    The Copilot uses RAG to search through candidate resumes and skills to answer your queries.
    """
    # In a real app, current_user.id would link to a Recruiter profile.
    # For simplicity, we use the user.id as the recruiter_id
    service = CopilotService(db)
    response = await service.ask_question(current_user.id, query.session_id, query.message)
    return response

@router.get(
    "/history/{session_id}",
    response_model=List[ChatHistoryMessage],
    status_code=status.HTTP_200_OK,
    summary="Get Chat History",
)
async def get_chat_history(
    session_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Retrieves the chat history for a specific Copilot session.
    """
    stmt = select(RecruiterChatHistory).where(RecruiterChatHistory.session_id == session_id).order_by(RecruiterChatHistory.timestamp)
    res = await db.execute(stmt)
    records = res.scalars().all()
    
    return [
        ChatHistoryMessage(
            role=r.message_role,
            content=r.message_content,
            timestamp=r.timestamp
        ) for r in records
    ]
