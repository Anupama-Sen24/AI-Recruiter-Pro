import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_current_active_user, get_db
from app.models.user import User
from app.schemas.gap_schema import GapAnalysisResponse, GapAnalysisRequest
from app.services.gap.gap_service import GapService

router = APIRouter()

@router.post(
    "/analyze",
    response_model=GapAnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Perform Skill Gap Analysis",
)
async def analyze_skill_gap(
    request: GapAnalysisRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Compares the skills extracted from a resume against the skills required by a job description.
    Generates a list of existing skills, missing skills, recommended courses, and a learning roadmap.
    Stores the analysis in the database.
    """
    service = GapService(db)
    result = await service.analyze_skill_gap(
        resume_id=request.resume_id,
        job_id=request.job_id,
        job_description=request.job_description,
        current_user_id=current_user.id
    )
    return result
