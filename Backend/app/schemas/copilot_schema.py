from pydantic import BaseModel, Field
import uuid
from typing import List, Optional
from datetime import datetime

class CopilotQuery(BaseModel):
    session_id: str = Field(description="Unique session ID to maintain conversational memory")
    message: str = Field(description="The query from the recruiter")

class CopilotSource(BaseModel):
    candidate_id: uuid.UUID
    relevance_score: float
    excerpt: str

class CopilotResponse(BaseModel):
    reply: str
    sources: List[CopilotSource]

class ChatHistoryMessage(BaseModel):
    role: str
    content: str
    timestamp: datetime
