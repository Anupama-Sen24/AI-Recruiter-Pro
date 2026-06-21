from pydantic import BaseModel, Field
import uuid
from typing import Literal, List, Optional
from datetime import datetime

class InterviewCreate(BaseModel):
    candidate_id: uuid.UUID
    job_id: uuid.UUID
    mode: Literal["HR", "Technical", "System Design", "FAANG"]
    difficulty: Literal["Beginner", "Intermediate", "Expert"]

class InterviewResponseSchema(BaseModel):
    id: uuid.UUID
    candidate_id: uuid.UUID
    job_id: uuid.UUID
    mode: str
    difficulty: str
    status: str

class ChatMessage(BaseModel):
    role: Literal["ai", "candidate"]
    message: str

class InterviewFeedbackResponse(BaseModel):
    session_id: uuid.UUID
    communication_score: float
    technical_score: float
    detailed_feedback: str
