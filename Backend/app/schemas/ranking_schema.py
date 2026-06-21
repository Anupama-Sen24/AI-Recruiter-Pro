from pydantic import BaseModel, Field
import uuid
from typing import List

class ScoreBreakdown(BaseModel):
    skills_score: float = Field(description="Out of 35")
    experience_score: float = Field(description="Out of 25")
    projects_score: float = Field(description="Out of 15")
    education_score: float = Field(description="Out of 10")
    certifications_score: float = Field(description="Out of 10")
    achievements_score: float = Field(description="Out of 5")

class CandidateRankItem(BaseModel):
    candidate_id: uuid.UUID
    application_id: uuid.UUID
    first_name: str
    last_name: str
    overall_score: float = Field(description="Total score (0-100)")
    breakdown: ScoreBreakdown

class RankingResponse(BaseModel):
    job_id: uuid.UUID
    candidates: List[CandidateRankItem]
