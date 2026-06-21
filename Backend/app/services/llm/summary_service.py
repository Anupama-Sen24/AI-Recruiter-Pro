import uuid
import httpx
import json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from fastapi import HTTPException
from loguru import logger

from app.models.resume import Resume
from app.models.resume_summary import ResumeSummary
from app.schemas.summary_schema import SummaryResponse

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3"

SUMMARY_PROMPT_TEMPLATE = """
You are an expert Technical Recruiter. Your task is to review the following parsed resume data and generate a highly professional, recruiter-friendly summary.

Requirements:
1. The summary MUST be exactly 100 to 150 words.
2. Highlight the candidate's core expertise, years of experience (if discernible), top technical skills, and key achievements.
3. Maintain an objective, professional tone.
4. DO NOT output any conversational text or formatting outside of the summary itself. Provide ONLY the summary.

Parsed Resume Data:
{resume_data}
"""

class SummaryService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def _call_ollama(self, prompt: str) -> str:
        """
        Calls the local Ollama instance running Llama 3 to generate the summary.
        """
        payload = {
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.3, # Low temperature for professional consistency
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(OLLAMA_URL, json=payload)
                response.raise_for_status()
                data = response.json()
                return data.get("response", "").strip()
        except httpx.RequestError as e:
            logger.error(f"Failed to communicate with Ollama: {e}")
            raise HTTPException(status_code=503, detail="AI Service unavailable. Is Ollama running?")

    async def generate_summary(self, resume_id: uuid.UUID) -> SummaryResponse:
        """
        Generates a 100-150 word summary for a given resume using Llama 3 and stores it.
        """
        # 1. Fetch Resume
        stmt = select(Resume).where(Resume.id == resume_id)
        result = await self.db.execute(stmt)
        resume = result.scalar_one_or_none()

        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")

        # Use parsed_data if available, fallback to raw_text
        resume_content = ""
        if resume.parsed_data:
            resume_content = json.dumps(resume.parsed_data, indent=2)
        elif resume.raw_text:
            resume_content = resume.raw_text
        else:
            raise HTTPException(status_code=422, detail="Resume has no parsed or raw text data to summarize.")

        # 2. Format Prompt
        prompt = SUMMARY_PROMPT_TEMPLATE.format(resume_data=resume_content)

        # 3. Call LLM
        logger.info(f"Generating summary for Resume {resume_id} using {MODEL_NAME}")
        generated_summary = await self._call_ollama(prompt)

        # 4. Store in Database
        stmt_summary = select(ResumeSummary).where(ResumeSummary.resume_id == resume_id)
        res_summary = await self.db.execute(stmt_summary)
        summary_record = res_summary.scalar_one_or_none()

        if summary_record:
            summary_record.summary_text = generated_summary
        else:
            summary_record = ResumeSummary(
                resume_id=resume_id,
                summary_text=generated_summary
            )
            self.db.add(summary_record)
        
        await self.db.commit()

        return SummaryResponse(
            resume_id=resume_id,
            summary_text=generated_summary
        )
