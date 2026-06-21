from uuid import UUID
from typing import List

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.db.session import get_db
from app.models.user import User
from app.models.resume import Resume
from app.models.candidate import Candidate
from app.api.deps import get_current_user, require_role
from app.schemas.resume_schema import ResumeResponse
from app.schemas.parsing_schema import ParsedResumeResponse
from app.schemas.skill_schema import SkillExtractionResponse
from app.services.upload_service import UploadService
from app.services.parsing_service import ParsingService
from app.services.skills.skill_service import SkillExtractionService

router = APIRouter()


# ──────────────────────────────────────────────────────────────────────────────
# Upload
# ──────────────────────────────────────────────────────────────────────────────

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


# ──────────────────────────────────────────────────────────────────────────────
# List & Get
# ──────────────────────────────────────────────────────────────────────────────

@router.get("/", response_model=List[ResumeResponse])
async def list_resumes(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all resumes belonging to the current user's candidate profile."""
    # Find the candidate profile for this user
    cand_stmt = select(Candidate).where(Candidate.user_id == current_user.id)
    cand_result = await db.execute(cand_stmt)
    candidate = cand_result.scalar_one_or_none()

    if not candidate:
        # Recruiter / admin: return empty list (they don't own resumes)
        return []

    stmt = select(Resume).where(Resume.candidate_id == candidate.id).order_by(Resume.created_at.desc())
    result = await db.execute(stmt)
    return result.scalars().all()


@router.get("/{resume_id}", response_model=ResumeResponse)
async def get_resume(
    resume_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a single resume by ID."""
    stmt = select(Resume).where(Resume.id == resume_id)
    result = await db.execute(stmt)
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")
    return resume


# ──────────────────────────────────────────────────────────────────────────────
# Parse  (two routes: legacy /parse/{id} kept + new /{id}/parse for frontend)
# ──────────────────────────────────────────────────────────────────────────────

async def _do_parse(resume_id: UUID, db: AsyncSession, current_user: User) -> ParsedResumeResponse:
    parsing_service = ParsingService(db)
    return await parsing_service.parse_resume(resume_id, current_user.id)


@router.post("/parse/{resume_id}", response_model=ParsedResumeResponse)
async def parse_resume_legacy(
    resume_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("candidate"))
):
    """
    Parse a previously uploaded resume (legacy path: /parse/{resume_id}).
    Triggers the NLP pipeline to extract structured data from PDF/DOCX.
    """
    return await _do_parse(resume_id, db, current_user)


@router.post("/{resume_id}/parse", response_model=ParsedResumeResponse)
async def parse_resume(
    resume_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("candidate"))
):
    """
    Parse a previously uploaded resume (frontend path: /{resume_id}/parse).
    Triggers the NLP pipeline to extract structured data from PDF/DOCX.
    """
    return await _do_parse(resume_id, db, current_user)


# ──────────────────────────────────────────────────────────────────────────────
# Skill Extraction  (frontend calls /{id}/extract-skills on the /resumes prefix)
# ──────────────────────────────────────────────────────────────────────────────

@router.post("/{resume_id}/extract-skills", response_model=SkillExtractionResponse)
async def extract_skills_from_resume(
    resume_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Run the advanced skill extraction engine on a specific resume.
    Frontend calls this at /resumes/{resume_id}/extract-skills.
    """
    service = SkillExtractionService(db)
    return await service.extract_and_persist(resume_id, current_user.id)
