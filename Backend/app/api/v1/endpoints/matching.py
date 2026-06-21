from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_current_active_user, get_db
from app.models.user import User
from app.schemas.match_schema import MatchRequest, MatchResponse
from app.services.matching.matching_service import MatchingService

router = APIRouter()

@router.post(
    "/compute",
    response_model=MatchResponse,
    status_code=status.HTTP_200_OK,
    summary="Compute Semantic Resume-Job Match",
)
async def semantic_resume_job_match(
    request: MatchRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Computes a 0-100% semantic match score between a candidate's resume and a job description.
    Uses Sentence Transformers (all-MiniLM-L6-v2) for embeddings.
    """
    service = MatchingService(db)
    result = await service.match_resume_to_job(request.resume_id, request.job_id)
    return result
