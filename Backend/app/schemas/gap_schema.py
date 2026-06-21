from pydantic import BaseModel, Field
import uuid
from typing import List, Dict

class Course(BaseModel):
    title: str
    url: str
    skill: str

class RoadmapStep(BaseModel):
    week: int
    focus: str
    description: str

class GapAnalysisResponse(BaseModel):
    candidate_id: uuid.UUID
    job_id: uuid.UUID
    existing_skills: List[str]
    missing_skills: List[str]
    recommended_courses: List[Course]
    learning_roadmap: List[RoadmapStep]
