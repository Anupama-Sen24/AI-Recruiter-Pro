import uuid
from fastapi import APIRouter, Depends, status, WebSocket, WebSocketDisconnect, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.api.dependencies import get_current_active_user, get_db
from app.models.user import User
from app.schemas.interview_schema import InterviewCreate, InterviewResponseSchema, InterviewFeedbackResponse
from app.services.interview.interview_service import InterviewService
from app.db.session import async_session_maker

router = APIRouter()

@router.post(
    "/start",
    response_model=InterviewResponseSchema,
    status_code=status.HTTP_201_CREATED,
    summary="Start a new Mock Interview Session",
)
async def start_interview(
    request: InterviewCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    service = InterviewService(db)
    interview = await service.create_interview(
        candidate_id=request.candidate_id,
        job_id=request.job_id,
        mode=request.mode,
        difficulty=request.difficulty
    )
    return interview

@router.post(
    "/{session_id}/end",
    response_model=InterviewFeedbackResponse,
    status_code=status.HTTP_200_OK,
    summary="End Interview and Generate Feedback",
)
async def end_interview(
    session_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    service = InterviewService(db)
    feedback = await service.end_interview_and_evaluate(session_id)
    return feedback

@router.websocket("/{session_id}/ws")
async def interview_websocket(websocket: WebSocket, session_id: uuid.UUID):
    """
    WebSocket endpoint for real-time interview interaction.
    """
    await websocket.accept()
    logger.info(f"WebSocket connected for session: {session_id}")
    
    # We must use a standalone session for the websocket lifecycle
    async with async_session_maker() as db:
        service = InterviewService(db)
        
        try:
            # Send initial greeting/first question if no history exists
            state = await service.get_interview_state(session_id)
            if not state["messages"]:
                first_question = await service.process_next_turn(session_id)
                await websocket.send_text(first_question)

            while True:
                # Wait for candidate response
                candidate_text = await websocket.receive_text()
                
                if candidate_text.strip().lower() == "/end":
                    await websocket.send_text("Interview concluded. Generating feedback...")
                    break
                    
                # Save candidate response
                await service.save_message(session_id, "candidate", candidate_text)
                
                # Get AI response via LangGraph
                ai_response = await service.process_next_turn(session_id)
                
                # Send AI response back to client
                await websocket.send_text(ai_response)
                
        except WebSocketDisconnect:
            logger.info(f"WebSocket disconnected for session: {session_id}")
        except Exception as e:
            logger.error(f"WebSocket Error: {e}")
            try:
                await websocket.send_text("An internal error occurred. Please try again.")
            except:
                pass
