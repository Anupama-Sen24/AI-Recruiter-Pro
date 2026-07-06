import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from fastapi import HTTPException
from loguru import logger

from app.models.resume import Resume
from app.models.job_description import JobDescription
from app.models.skill_gap import SkillGap
from app.services.skills.skill_extractor import extract_skills
from app.schemas.gap_schema import GapAnalysisResponse, Course, RoadmapStep

class GapService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def analyze_skill_gap(
        self,
        resume_id: uuid.UUID,
        job_id: uuid.UUID | None = None,
        job_description: str | None = None,
        current_user_id: uuid.UUID | None = None
    ) -> GapAnalysisResponse:
        # 1. Fetch Resume
        stmt_resume = select(Resume).where(Resume.id == resume_id)
        res_resume = await self.db.execute(stmt_resume)
        resume = res_resume.scalar_one_or_none()
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")

        # 2. Resolve or Fetch Job Description
        if not job_id and job_description and current_user_id:
            from app.services.matching.job_helper import get_or_create_job_description
            job_id = await get_or_create_job_description(self.db, None, job_description, current_user_id)
        elif not job_id:
            raise HTTPException(status_code=400, detail="Either job_id or job_description must be provided.")

        stmt_job = select(JobDescription).where(JobDescription.id == job_id)
        res_job = await self.db.execute(stmt_job)
        job = res_job.scalar_one_or_none()
        if not job:
            raise HTTPException(status_code=404, detail="Job Description not found")

        # 3. Get Resume Skills
        resume_skills_set = set()
        if resume.extracted_skills and "all_skills" in resume.extracted_skills:
            resume_skills_set = {s["name"].lower() for s in resume.extracted_skills["all_skills"]}

        # 4. Get Job Skills (Extract on the fly if needed)
        job_skills_data = extract_skills(job.description)
        job_skills_set = {s["name"].lower() for s in job_skills_data["all_skills"]}

        # 5. Compare Skills
        existing_skills = list(job_skills_set.intersection(resume_skills_set))
        missing_skills = list(job_skills_set.difference(resume_skills_set))

        # 6. Generate Recommendations and Roadmap
        courses = []
        roadmap = []
        
        for i, skill in enumerate(missing_skills):
            # Recommend a course for each missing skill
            courses.append(Course(
                title=f"Mastering {skill.title()} for Professionals",
                url=f"https://www.coursera.org/search?query={skill}",
                skill=skill
            ))
            
            # Create a 2-week block in the roadmap for each missing skill
            start_week = (i * 2) + 1
            roadmap.append(RoadmapStep(
                week=start_week,
                focus=f"Foundations of {skill.title()}",
                description=f"Learn the basic syntax, concepts, and core mechanics of {skill}."
            ))
            roadmap.append(RoadmapStep(
                week=start_week + 1,
                focus=f"Advanced {skill.title()} & Projects",
                description=f"Apply {skill} to real-world scenarios and build a portfolio project."
            ))

        # 7. Store in Database
        # Check if record exists
        stmt_gap = select(SkillGap).where(SkillGap.candidate_id == resume.candidate_id, SkillGap.job_id == job_id)
        res_gap = await self.db.execute(stmt_gap)
        gap_record = res_gap.scalar_one_or_none()

        if gap_record:
            gap_record.met_skills = {"skills": existing_skills}
            gap_record.missing_skills = {"skills": missing_skills}
            gap_record.recommended_courses = {"courses": [c.model_dump() for c in courses]}
            gap_record.learning_roadmap = {"steps": [r.model_dump() for r in roadmap]}
        else:
            gap_record = SkillGap(
                candidate_id=resume.candidate_id,
                job_id=job_id,
                met_skills={"skills": existing_skills},
                missing_skills={"skills": missing_skills},
                transferable_skills={},
                recommended_courses={"courses": [c.model_dump() for c in courses]},
                learning_roadmap={"steps": [r.model_dump() for r in roadmap]}
            )
            self.db.add(gap_record)
        
        await self.db.commit()

        # 8. Return Response
        return GapAnalysisResponse(
            candidate_id=resume.candidate_id,
            job_id=job_id,
            existing_skills=existing_skills,
            missing_skills=missing_skills,
            recommended_courses=courses,
            learning_roadmap=roadmap
        )
