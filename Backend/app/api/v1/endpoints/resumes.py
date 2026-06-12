from fastapi import APIRouter, Depends, UploadFile, File, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.user import User
from app.api.deps import get_current_user, require_role
from app.schemas.resume_schema import ResumeResponse
from app.services.upload_service import UploadService

router = APIRouter()

@router.post("/upload", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("candidate"))
):
    """
    Upload a resume (PDF/DOCX).
    Must be logged in as a candidate.
    """
    upload_service = UploadService(db)
    resume = await upload_service.save_resume(file, current_user)
    return resume
