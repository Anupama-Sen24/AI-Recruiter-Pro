import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.job_description import JobDescription
from app.models.recruiter import Recruiter
from app.models.user import User

async def get_or_create_job_description(
    db: AsyncSession,
    job_id: uuid.UUID | None,
    job_description: str | None,
    current_user_id: uuid.UUID
) -> uuid.UUID:
    """
    Finds a JobDescription by ID, or finds/creates one by description text.
    """
    if job_id:
        # Check if exists
        stmt = select(JobDescription).where(JobDescription.id == job_id)
        res = await db.execute(stmt)
        if res.scalar_one_or_none():
            return job_id
        
    if job_description:
        # Check if description matches existing
        stmt = select(JobDescription).where(JobDescription.description == job_description)
        res = await db.execute(stmt)
        job = res.scalar_one_or_none()
        if job:
            return job.id
        
        # Create a new JobDescription
        # 1. Try to find a recruiter for the current user
        stmt_rec = select(Recruiter).where(Recruiter.user_id == current_user_id)
        res_rec = await db.execute(stmt_rec)
        recruiter = res_rec.scalar_one_or_none()
        
        if not recruiter:
            # 2. Try to find any recruiter
            stmt_any = select(Recruiter).limit(1)
            res_any = await db.execute(stmt_any)
            recruiter = res_any.scalar_one_or_none()
            
            if not recruiter:
                # 3. Create a dummy recruiter if none exists
                # We need a user with recruiter role or fallback to system
                stmt_rec_user = select(User).where(User.role == "recruiter").limit(1)
                res_rec_user = await db.execute(stmt_rec_user)
                rec_user = res_rec_user.scalar_one_or_none()
                rec_user_id = rec_user.id if rec_user else current_user_id
                
                recruiter = Recruiter(
                    user_id=rec_user_id,
                    first_name="System",
                    last_name="Recruiter",
                    company="System Default"
                )
                db.add(recruiter)
                await db.flush()
                
        # 4. Create JobDescription
        job = JobDescription(
            recruiter_id=recruiter.id,
            title="Pasted Job Description",
            description=job_description,
            is_active=True
        )
        db.add(job)
        await db.flush()
        return job.id

    raise ValueError("Either job_id or job_description must be provided.")
