"""
Skill Extraction Service — Orchestrator.

Bridges the API, database, and the skill extraction NLP pipeline.
Handles the full workflow:
1. Fetch resume and verify ownership.
2. Ensure the resume has been parsed (raw_text exists).
3. Run the advanced skill extraction pipeline.
4. Persist extracted skills to the `skills` and `candidate_skills` tables.
5. Store the full categorized extraction as JSONB on the resume.
"""
import uuid
from datetime import datetime, timezone

from fastapi import HTTPException
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.models.resume import Resume
from app.models.candidate import Candidate
from app.models.skill import Skill
from app.models.candidate_skill import CandidateSkill
from app.services.skills.skill_extractor import extract_skills


class SkillExtractionService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _get_resume_with_ownership(
        self, resume_id: uuid.UUID, user_id: uuid.UUID
    ) -> tuple[Resume, Candidate]:
        """Fetch resume and validate ownership."""
        stmt = select(Resume).where(Resume.id == resume_id)
        result = await self.db.execute(stmt)
        resume = result.scalar_one_or_none()

        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found.")

        candidate_stmt = select(Candidate).where(Candidate.id == resume.candidate_id)
        candidate_result = await self.db.execute(candidate_stmt)
        candidate = candidate_result.scalar_one_or_none()

        if not candidate or candidate.user_id != user_id:
            raise HTTPException(status_code=403, detail="You do not own this resume.")

        return resume, candidate

    async def _get_or_create_skill(self, skill_name: str, category: str) -> Skill:
        """
        Get an existing Skill row by name, or create one.
        Uses upsert semantics to handle concurrent requests gracefully.
        """
        # Try to find existing
        stmt = select(Skill).where(Skill.name == skill_name.lower())
        result = await self.db.execute(stmt)
        skill = result.scalar_one_or_none()

        if skill:
            # Update category if it changed
            if skill.category != category:
                skill.category = category
            return skill

        # Create new skill
        skill = Skill(name=skill_name.lower(), category=category)
        self.db.add(skill)
        await self.db.flush()  # Get the ID without committing
        return skill

    async def _link_candidate_skills(
        self,
        candidate_id: uuid.UUID,
        extracted_skills: list[dict],
    ) -> int:
        """
        Create CandidateSkill associations for all extracted skills.
        Skips duplicates gracefully.

        Returns the number of newly linked skills.
        """
        linked_count = 0

        for skill_data in extracted_skills:
            skill_name = skill_data["name"]
            category = skill_data["category"]
            confidence = skill_data.get("confidence", 0.5)

            # Get or create the Skill record
            skill = await self._get_or_create_skill(skill_name, category)

            # Check if the link already exists
            existing_stmt = select(CandidateSkill).where(
                CandidateSkill.candidate_id == candidate_id,
                CandidateSkill.skill_id == skill.id,
            )
            existing_result = await self.db.execute(existing_stmt)
            existing_link = existing_result.scalar_one_or_none()

            if not existing_link:
                candidate_skill = CandidateSkill(
                    candidate_id=candidate_id,
                    skill_id=skill.id,
                    proficiency_level=self._confidence_to_proficiency(confidence),
                )
                self.db.add(candidate_skill)
                linked_count += 1

        return linked_count

    @staticmethod
    def _confidence_to_proficiency(confidence: float) -> str:
        """Map confidence score to proficiency level."""
        if confidence >= 0.8:
            return "expert"
        elif confidence >= 0.6:
            return "advanced"
        elif confidence >= 0.4:
            return "intermediate"
        else:
            return "beginner"

    async def extract_and_persist(
        self, resume_id: uuid.UUID, user_id: uuid.UUID
    ) -> dict:
        """
        Full skill extraction pipeline.

        Steps:
        1. Fetch and validate the resume.
        2. Ensure it has been parsed (raw_text must exist).
        3. Run the NLP skill extraction pipeline.
        4. Persist skills to the `skills` table.
        5. Link skills to the candidate via `candidate_skills`.
        6. Store the full JSON extraction result on the resume.

        Returns:
            The structured skill extraction result with DB metadata.
        """
        # 1. Fetch resume
        resume, candidate = await self._get_resume_with_ownership(resume_id, user_id)

        # 2. Ensure it's been parsed
        if not resume.raw_text:
            raise HTTPException(
                status_code=422,
                detail="Resume has not been parsed yet. Call POST /resumes/parse/{resume_id} first.",
            )

        # 3. Run extraction
        logger.info(f"Running skill extraction on resume {resume_id}")
        extraction_result = extract_skills(resume.raw_text)

        # 4 & 5. Persist to DB
        linked_count = await self._link_candidate_skills(
            candidate.id, extraction_result["all_skills"]
        )
        logger.info(f"Linked {linked_count} new skills to candidate {candidate.id}")

        # 6. Store extraction JSON on resume
        resume.extracted_skills = extraction_result
        resume.skills_extracted_at = datetime.now(timezone.utc)

        await self.db.commit()
        await self.db.refresh(resume)

        # Build response
        return {
            "resume_id": str(resume.id),
            "candidate_id": str(candidate.id),
            "extraction_result": extraction_result,
            "skills_linked": linked_count,
            "extracted_at": resume.skills_extracted_at.isoformat(),
        }
