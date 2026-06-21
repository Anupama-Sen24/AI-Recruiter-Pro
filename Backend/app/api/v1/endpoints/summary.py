import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_current_active_user, get_db
from app.models.user import User
from app.schemas.summary_schema import SummaryResponse
from app.services.llm.summary_service import SummaryService

router = APIRouter()

@router.post(
    "/{resume_id}/generate",
    response_model=SummaryResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate Recruiter-Friendly Resume Summary",
)
async def generate_resume_summary(
    resume_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Invokes the Ollama/Llama 3 AI model to digest the parsed candidate data 
    and output a 100-150 word professional summary. Stores result in the database.
    """
    service = SummaryService(db)
    result = await service.generate_summary(resume_id)
    return result
