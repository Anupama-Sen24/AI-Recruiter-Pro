import os
import uuid
import aiofiles
from fastapi import UploadFile, HTTPException
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.config import settings
from app.models.resume import Resume
from app.models.user import User
from app.models.candidate import Candidate

class UploadService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def validate_file(self, file: UploadFile) -> None:
        # 1. Validate Extension
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in settings.ALLOWED_EXTENSIONS:
            logger.warning(f"Invalid file type attempted: {ext}")
            raise HTTPException(status_code=400, detail=f"File type not allowed. Supported types: {', '.join(settings.ALLOWED_EXTENSIONS)}")
        
        # 2. Validate Size
        file.file.seek(0, 2) # Move to end of file
        file_size = file.file.tell() # Get current position (size)
        file.file.seek(0) # Reset to beginning
        
        if file_size > settings.MAX_UPLOAD_SIZE:
            logger.warning(f"File too large: {file_size} bytes")
            raise HTTPException(status_code=400, detail=f"File exceeds maximum size of {settings.MAX_UPLOAD_SIZE / (1024*1024)} MB")

    async def save_resume(self, file: UploadFile, current_user: User) -> Resume:
        await self.validate_file(file)
        
        # Verify the user is a candidate and get their candidate profile
        stmt = select(Candidate).where(Candidate.user_id == current_user.id)
        result = await self.db.execute(stmt)
        candidate = result.scalar_one_or_none()
        
        if not candidate:
            raise HTTPException(status_code=403, detail="Only candidates can upload resumes.")

        # Generate safe unique filename
        ext = os.path.splitext(file.filename)[1].lower()
        safe_filename = f"{uuid.uuid4()}{ext}"
        file_path = os.path.join(settings.UPLOAD_DIR, safe_filename)
        
        # Save file to disk asynchronously
        try:
            async with aiofiles.open(file_path, 'wb') as out_file:
                content = await file.read()
                await out_file.write(content)
            logger.info(f"File saved successfully at {file_path}")
        except Exception as e:
            logger.error(f"Failed to save file: {str(e)}")
            raise HTTPException(status_code=500, detail="Failed to save file to disk.")
            
        # Store metadata in DB
        db_resume = Resume(
            candidate_id=candidate.id,
            file_path=file_path
            # raw_text is left null for Phase 5 (Parsing)
        )
        self.db.add(db_resume)
        await self.db.commit()
        await self.db.refresh(db_resume)
        
        return db_resume
