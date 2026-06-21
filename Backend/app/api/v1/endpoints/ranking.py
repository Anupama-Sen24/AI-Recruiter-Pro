import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_current_active_user, get_db
from app.models.user import User
from app.schemas.ranking_schema import RankingResponse
from app.services.ranking.ranking_service import RankingService

router = APIRouter()

@router.post(
    "/jobs/{job_id}/rank",
    response_model=RankingResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Ranked Candidates for a Job",
)
async def get_job_candidate_ranking(
    job_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Ranks candidates for a specific job description based on a weighted algorithm:
    Skills (35%), Experience (25%), Projects (15%), Education (10%), Certifications (10%), Achievements (5%).
    Returns the candidates ordered descending by final score.
    """
    service = RankingService(db)
    result = await service.rank_candidates_for_job(job_id)
    return result

