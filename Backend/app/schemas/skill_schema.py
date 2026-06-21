"""
Pydantic Schemas for Skill Extraction.

Defines the structured response models for the skill extraction API.
"""
from pydantic import BaseModel, Field
from typing import Optional
from uuid import UUID
from datetime import datetime


class ExtractedSkillItem(BaseModel):
    """A single extracted skill with its confidence score."""
    name: str = Field(description="Normalized skill name")
    confidence: float = Field(description="Extraction confidence (0.0 – 1.0)")


class CategorizedSkills(BaseModel):
    """Skills grouped by category."""
    programming_languages: list[ExtractedSkillItem] = Field(default_factory=list)
    frameworks: list[ExtractedSkillItem] = Field(default_factory=list)
    databases: list[ExtractedSkillItem] = Field(default_factory=list)
    cloud_technologies: list[ExtractedSkillItem] = Field(default_factory=list)
    ai_ml: list[ExtractedSkillItem] = Field(default_factory=list)
    tools: list[ExtractedSkillItem] = Field(default_factory=list)
    soft_skills: list[ExtractedSkillItem] = Field(default_factory=list)


class SkillWithCategory(BaseModel):
    """A single skill with its category and confidence."""
    name: str
    category: str
    confidence: float


class CategoryCounts(BaseModel):
    """Count of skills per category."""
    programming_languages: int = 0
    frameworks: int = 0
    databases: int = 0
    cloud_technologies: int = 0
    ai_ml: int = 0
    tools: int = 0
    soft_skills: int = 0


class SkillExtractionResult(BaseModel):
    """Full extraction result from the NLP pipeline."""
    categorized_skills: CategorizedSkills
    all_skills: list[SkillWithCategory] = Field(default_factory=list)
    total_count: int = 0
    category_counts: CategoryCounts = Field(default_factory=CategoryCounts)


class SkillExtractionResponse(BaseModel):
    """API response for the skill extraction endpoint."""
    resume_id: str
    candidate_id: str
    extraction_result: SkillExtractionResult
    skills_linked: int = Field(description="Number of new skill-candidate links created")
    extracted_at: str = Field(description="ISO timestamp of extraction")
