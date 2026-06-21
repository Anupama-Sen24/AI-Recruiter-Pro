import uuid
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from fastapi import HTTPException
from loguru import logger

from app.models.job_description import JobDescription
from app.models.application import Application
from app.models.candidate import Candidate
from app.models.candidate_score import CandidateScore
from app.models.resume import Resume
from app.services.matching.matching_service import MatchingService
from app.schemas.ranking_schema import RankingResponse, CandidateRankItem, ScoreBreakdown

class RankingService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.matching_service = MatchingService(db)

    async def _get_applications_for_job(self, job_id: uuid.UUID) -> List[Application]:
        stmt = (
            select(Application)
            .where(Application.job_id == job_id)
            .options(
                selectinload(Application.candidate).selectinload(Candidate.experiences),
                selectinload(Application.candidate).selectinload(Candidate.projects),
                selectinload(Application.candidate).selectinload(Candidate.educations),
                selectinload(Application.candidate).selectinload(Candidate.certifications),
                selectinload(Application.candidate).selectinload(Candidate.resumes),
                selectinload(Application.score)
            )
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def rank_candidates_for_job(self, job_id: uuid.UUID) -> RankingResponse:
        """
        Rank all candidates for a given job.
        Scoring Weights:
        - Skills Match = 35%
        - Experience = 25%
        - Projects = 15%
        - Education = 10%
        - Certifications = 10%
        - Achievements = 5%
        """
        # Ensure job exists
        job_stmt = select(JobDescription).where(JobDescription.id == job_id)
        job_res = await self.db.execute(job_stmt)
        if not job_res.scalar_one_or_none():
            raise HTTPException(status_code=404, detail="Job not found")

        applications = await self._get_applications_for_job(job_id)
        ranked_candidates = []

        for app in applications:
            candidate = app.candidate
            
            # 1. Skills Match (35%) -> Use Semantic Matching Service 
            # (assuming highest match score from candidate's resumes)
            skills_score = 0.0
            if candidate.resumes:
                best_resume = candidate.resumes[0]
                try:
                    match_result = await self.matching_service.match_resume_to_job(best_resume.id, job_id)
                    # Semantic score is 0-100. Normalize to 35% max
                    skills_score = round((match_result["match_score"] / 100.0) * 35.0, 2)
                except Exception as e:
                    logger.error(f"Error matching resume {best_resume.id} for job {job_id}: {e}")

            # 2. Experience (25%)
            # Simple heuristic: 5 points per experience entry, max 25
            exp_count = len(candidate.experiences)
            experience_score = min(25.0, exp_count * 5.0)

            # 3. Projects (15%)
            # 5 points per project, max 15
            proj_count = len(candidate.projects)
            projects_score = min(15.0, proj_count * 5.0)

            # 4. Education (10%)
            # 10 points if any education exists
            edu_count = len(candidate.educations)
            education_score = 10.0 if edu_count > 0 else 0.0

            # 5. Certifications (10%)
            # 5 points per certification, max 10
            cert_count = len(candidate.certifications)
            certifications_score = min(10.0, cert_count * 5.0)

            # 6. Achievements (5%)
            # Check parsed_data in resume for achievements
            achievements_score = 0.0
            if candidate.resumes and candidate.resumes[0].parsed_data:
                parsed = candidate.resumes[0].parsed_data
                achievements = parsed.get("achievements", [])
                achievements_score = 5.0 if len(achievements) > 0 else 0.0

            # Total
            overall_score = round(
                skills_score + experience_score + projects_score +
                education_score + certifications_score + achievements_score, 
                2
            )

            # Save to Database
            if app.score:
                app.score.overall_match_score = overall_score
                app.score.skill_match_score = skills_score
                app.score.experience_match_score = experience_score
                app.score.projects_score = projects_score
                app.score.education_score = education_score
                app.score.certifications_score = certifications_score
                app.score.achievements_score = achievements_score
            else:
                score_record = CandidateScore(
                    application_id=app.id,
                    overall_match_score=overall_score,
                    skill_match_score=skills_score,
                    experience_match_score=experience_score,
                    projects_score=projects_score,
                    education_score=education_score,
                    certifications_score=certifications_score,
                    achievements_score=achievements_score
                )
                self.db.add(score_record)

            ranked_candidates.append(CandidateRankItem(
                candidate_id=candidate.id,
                application_id=app.id,
                first_name=candidate.first_name,
                last_name=candidate.last_name,
                overall_score=overall_score,
                breakdown=ScoreBreakdown(
                    skills_score=skills_score,
                    experience_score=experience_score,
                    projects_score=projects_score,
                    education_score=education_score,
                    certifications_score=certifications_score,
                    achievements_score=achievements_score
                )
            ))

        await self.db.commit()

        # Sort descending
        ranked_candidates.sort(key=lambda x: x.overall_score, reverse=True)

        return RankingResponse(job_id=job_id, candidates=ranked_candidates)
