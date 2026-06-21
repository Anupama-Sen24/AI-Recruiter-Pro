"""
Resume Parsing Service — Orchestrator.

Bridges the API layer, database, and the parser engine.
Fetches resume records, triggers extraction and NLP parsing,
then persists the structured results back to PostgreSQL.
"""
import uuid
from datetime import datetime, timezone

from fastapi import HTTPException
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.resume import Resume
from app.services.parser.extractor import extract_text
from app.services.parser.nlp_engine import parse_resume_text


class ParsingService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def parse_resume(self, resume_id: uuid.UUID, user_id: uuid.UUID) -> Resume:
        """
        Full parsing pipeline for a single resume.

        Steps:
        1. Fetch the Resume record and verify ownership.
        2. Extract raw text from the file on disk.
        3. Run the NLP engine to produce structured JSON.
        4. Persist raw_text and parsed_data back to the Resume row.

        Args:
            resume_id: UUID of the resume to parse.
            user_id: UUID of the requesting user (for ownership check).

        Returns:
            Updated Resume ORM object with parsed data populated.
        """
        # --- 1. Fetch resume from DB ---
        stmt = select(Resume).where(Resume.id == resume_id)
        result = await self.db.execute(stmt)
        resume = result.scalar_one_or_none()

        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found.")

        # Ownership check: the resume's candidate must belong to this user.
        # We load the candidate relationship to verify.
        from app.models.candidate import Candidate
        candidate_stmt = select(Candidate).where(Candidate.id == resume.candidate_id)
        candidate_result = await self.db.execute(candidate_stmt)
        candidate = candidate_result.scalar_one_or_none()

        if not candidate or candidate.user_id != user_id:
            raise HTTPException(status_code=403, detail="You do not own this resume.")

        # --- 2. Extract raw text ---
        logger.info(f"Extracting text from resume {resume_id} at {resume.file_path}")
        try:
            raw_text = extract_text(resume.file_path)
        except FileNotFoundError:
            raise HTTPException(status_code=404, detail="Resume file not found on disk.")
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

        if not raw_text.strip():
            raise HTTPException(
                status_code=422,
                detail="Could not extract any text from the resume. The file may be image-based or corrupted.",
            )

        # --- 3. NLP Parsing ---
        logger.info(f"Running NLP parser on resume {resume_id}")
        parsed_data = parse_resume_text(raw_text)

        # --- 4. Persist results ---
        resume.raw_text = raw_text
        resume.parsed_data = parsed_data
        resume.is_parsed = True
        resume.parsed_at = datetime.now(timezone.utc)

        await self.db.commit()
        await self.db.refresh(resume)

        logger.info(f"Resume {resume_id} parsed and saved successfully.")
        return resume
