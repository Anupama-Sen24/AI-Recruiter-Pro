import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_active_user, get_db
from app.models.user import User
from app.schemas.skill_schema import SkillExtractionResponse
from app.services.skills.skill_service import SkillExtractionService

router = APIRouter()

@router.post(
    "/extract/{resume_id}",
    response_model=SkillExtractionResponse,
    status_code=status.HTTP_200_OK,
    summary="Extract and categorize skills from a parsed resume",
)
async def extract_skills_from_resume(
    resume_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Run the advanced skill extraction engine on a specific resume.
    
    This endpoint:
    1. Validates that the user owns the resume.
    2. Ensures the resume has already been parsed (has raw text).
    3. Runs the multi-strategy NLP skill extraction pipeline.
    4. Persists the extracted skills to the DB.
    5. Links the skills to the candidate.
    6. Stores the structured extraction result on the resume.
    """
    service = SkillExtractionService(db)
    result = await service.extract_and_persist(resume_id, current_user.id)
    return result
