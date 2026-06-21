from pydantic import BaseModel, Field
import uuid

class MatchResponse(BaseModel):
    candidate_id: str
    job_id: str
    match_score: float = Field(description="Cosine similarity percentage (0.0 to 100.0)")

class MatchRequest(BaseModel):
    resume_id: uuid.UUID
    job_id: uuid.UUID
