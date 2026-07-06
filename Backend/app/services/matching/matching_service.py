import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from fastapi import HTTPException
from loguru import logger

from app.models.resume import Resume
from app.models.job_description import JobDescription
from app.services.matching.embedding_service import EmbeddingService

class MatchingService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.embedding_service = EmbeddingService()

    async def _get_resume(self, resume_id: uuid.UUID) -> Resume:
        stmt = select(Resume).where(Resume.id == resume_id)
        result = await self.db.execute(stmt)
        resume = result.scalar_one_or_none()
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        return resume

    async def _get_job(self, job_id: uuid.UUID) -> JobDescription:
        stmt = select(JobDescription).where(JobDescription.id == job_id)
        result = await self.db.execute(stmt)
        job = result.scalar_one_or_none()
        if not job:
            raise HTTPException(status_code=404, detail="Job Description not found")
        return job

    async def match_resume_to_job(self, resume_id: uuid.UUID, job_id: uuid.UUID) -> dict:
        """
        Generates/fetches embeddings for the resume and job, computes similarity,
        and returns the match percentage.
        """
        resume = await self._get_resume(resume_id)
        job = await self._get_job(job_id)

        # 1. Ensure Resume Embedding
        if not resume.embedding:
            if not resume.raw_text:
                raise HTTPException(status_code=422, detail="Resume has not been parsed. No text available to embed.")
            logger.info(f"Generating embedding for Resume {resume_id}")
            resume.embedding = self.embedding_service.generate_embedding(resume.raw_text)
            self.db.add(resume)

        # 2. Ensure Job Description Embedding
        if not job.embedding:
            logger.info(f"Generating embedding for Job {job_id}")
            # Combine title, department, description, requirements into one text block
            job_text = f"Title: {job.title}\nDescription: {job.description}"
            job.embedding = self.embedding_service.generate_embedding(job_text)
            self.db.add(job)

        await self.db.commit()

        # 3. Compute Cosine Similarity & Match Percentage
        match_score = self.embedding_service.calculate_match_percentage(resume.embedding, job.embedding)

        logger.info(f"Computed match score {match_score} for Resume {resume_id} and Job {job_id}")

        return {
            "candidate_id": str(resume.candidate_id),
            "job_id": str(job.id),
            "match_score": match_score
        }

    async def batch_match_resumes(self, job_id: uuid.UUID) -> list[dict]:
        """
        Retrieves all active resumes, generates similarity scores against the job,
        and returns them.
        """
        job = await self._get_job(job_id)
        if not job.embedding:
            logger.info(f"Generating embedding for Job {job_id}")
            job_text = f"Title: {job.title}\nDescription: {job.description}"
            job.embedding = self.embedding_service.generate_embedding(job_text)
            self.db.add(job)
            await self.db.commit()

        stmt = select(Resume)
        result = await self.db.execute(stmt)
        resumes = result.scalars().all()

        results = []
        for resume in resumes:
            if not resume.raw_text:
                continue
            if not resume.embedding:
                logger.info(f"Generating embedding for Resume {resume.id}")
                resume.embedding = self.embedding_service.generate_embedding(resume.raw_text)
                self.db.add(resume)
            
            match_score = self.embedding_service.calculate_match_percentage(resume.embedding, job.embedding)
            results.append({
                "candidate_id": str(resume.candidate_id),
                "job_id": str(job.id),
                "match_score": match_score
            })

        if resumes:
            await self.db.commit()

        return results
