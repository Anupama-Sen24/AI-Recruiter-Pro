from typing import List
from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.dependencies import get_current_active_user, get_db
from app.models.user import User
from app.schemas.match_schema import MatchRequest, MatchResponse, BatchMatchRequest
from app.services.matching.matching_service import MatchingService
from app.services.matching.job_helper import get_or_create_job_description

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
    job_id = request.job_id
    if not job_id and request.job_description:
        job_id = await get_or_create_job_description(db, None, request.job_description, current_user.id)
    elif not job_id:
        raise HTTPException(status_code=400, detail="Either job_id or job_description must be provided.")

    service = MatchingService(db)
    result = await service.match_resume_to_job(request.resume_id, job_id)
    return result

@router.post(
    "/batch",
    response_model=List[MatchResponse],
    status_code=status.HTTP_200_OK,
    summary="Batch Compute Semantic Matches",
)
async def batch_semantic_match(
    request: BatchMatchRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Computes semantic match scores for all candidates' resumes against the provided job description.
    """
    job_id = await get_or_create_job_description(db, None, request.job_description, current_user.id)
    service = MatchingService(db)
    results = await service.batch_match_resumes(job_id)
    return results
