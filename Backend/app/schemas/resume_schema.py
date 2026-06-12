from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime

class ResumeResponse(BaseModel):
    id: UUID
    candidate_id: UUID
    file_path: str
    raw_text: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}
