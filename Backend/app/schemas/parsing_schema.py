"""
Pydantic Schemas for Resume Parsing.

Defines the structured response models returned by the parsing API.
"""
from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from datetime import datetime


class ParsedResumeData(BaseModel):
    """The structured data extracted from a resume by the NLP engine."""
    name: str = Field(default="", description="Candidate's full name")
    email: str = Field(default="", description="Candidate's email address")
    phone: str = Field(default="", description="Candidate's phone number")
    linkedin: str = Field(default="", description="LinkedIn profile URL")
    github: str = Field(default="", description="GitHub profile URL")
    skills: list[str] = Field(default_factory=list, description="List of extracted skills")
    education: list[str] = Field(default_factory=list, description="Education entries")
    experience: list[str] = Field(default_factory=list, description="Work experience entries")
    certifications: list[str] = Field(default_factory=list, description="Certification entries")
    projects: list[str] = Field(default_factory=list, description="Project entries")
    achievements: list[str] = Field(default_factory=list, description="Achievement/award entries")


class ParsedResumeResponse(BaseModel):
    """Full API response after parsing a resume."""
    id: UUID
    candidate_id: UUID
    file_path: str
    raw_text: Optional[str] = None
    parsed_data: Optional[ParsedResumeData] = None
    is_parsed: bool = False
    parsed_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}
