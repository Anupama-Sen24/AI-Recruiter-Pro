from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.user import User
from app.models.candidate import Candidate
from app.models.recruiter import Recruiter
from app.schemas.user_schema import UserCreate
from app.core.security import get_password_hash
from typing import Optional

class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_user_by_email(self, email: str) -> Optional[User]:
        stmt = select(User).where(User.email == email)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_user(self, user_in: UserCreate) -> User:
        # Create base user
        db_user = User(
            email=user_in.email,
            password_hash=get_password_hash(user_in.password),
            role=user_in.role
        )
        self.db.add(db_user)
        await self.db.flush() # flush to get db_user.id
        
        # Create specific profile based on role
        if user_in.role == "candidate":
            candidate = Candidate(
                user_id=db_user.id,
                first_name=user_in.first_name,
                last_name=user_in.last_name
            )
            self.db.add(candidate)
        elif user_in.role == "recruiter":
            recruiter = Recruiter(
                user_id=db_user.id,
                first_name=user_in.first_name,
                last_name=user_in.last_name,
                company=user_in.company
            )
            self.db.add(recruiter)
            
        await self.db.commit()
        await self.db.refresh(db_user)
        return db_user
