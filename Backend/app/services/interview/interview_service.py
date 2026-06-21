import uuid
import json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from fastapi import HTTPException
from loguru import logger

from app.models.mock_interview import MockInterview
from app.models.interview_response import InterviewResponse
from app.models.interview_feedback import InterviewFeedback
from app.models.candidate import Candidate
from app.models.job_description import JobDescription
from app.models.resume import Resume
from app.services.interview.graph import interview_graph, InterviewState

class InterviewService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_interview(self, candidate_id: uuid.UUID, job_id: uuid.UUID, mode: str, difficulty: str) -> MockInterview:
        interview = MockInterview(
            candidate_id=candidate_id,
            job_id=job_id,
            mode=mode,
            difficulty=difficulty,
            status="InProgress"
        )
        self.db.add(interview)
        await self.db.commit()
        await self.db.refresh(interview)
        return interview

    async def get_interview_state(self, session_id: uuid.UUID) -> InterviewState:
        # Load interview with candidate, job, and responses
        stmt = (
            select(MockInterview)
            .where(MockInterview.id == session_id)
            .options(
                selectinload(MockInterview.responses),
                selectinload(MockInterview.feedback)
            )
        )
        res = await self.db.execute(stmt)
        interview = res.scalar_one_or_none()

        if not interview:
            raise HTTPException(status_code=404, detail="Interview session not found")

        # Get Resume Context
        candidate_stmt = select(Candidate).where(Candidate.id == interview.candidate_id).options(selectinload(Candidate.resumes))
        cand_res = await self.db.execute(candidate_stmt)
        candidate = cand_res.scalar_one()
        resume_context = "No resume provided."
        if candidate.resumes:
            resume = candidate.resumes[0]
            if resume.parsed_data:
                resume_context = json.dumps(resume.parsed_data)
            elif resume.raw_text:
                resume_context = resume.raw_text

        # Get Job Context
        job_stmt = select(JobDescription).where(JobDescription.id == interview.job_id)
        job_res = await self.db.execute(job_stmt)
        job = job_res.scalar_one()
        job_context = job.description

        # Format Messages
        messages = [{"role": r.role, "content": r.message} for r in sorted(interview.responses, key=lambda x: x.timestamp)]

        return {
            "messages": messages,
            "mode": interview.mode,
            "difficulty": interview.difficulty,
            "resume_context": resume_context,
            "job_context": job_context,
            "is_completed": interview.status == "Completed",
            "feedback": interview.feedback.detailed_feedback if interview.feedback else "",
            "communication_score": float(interview.feedback.communication_score) if interview.feedback else 0.0,
            "technical_score": float(interview.feedback.technical_score) if interview.feedback else 0.0,
        }

    async def save_message(self, session_id: uuid.UUID, role: str, content: str):
        response = InterviewResponse(
            session_id=session_id,
            role=role,
            message=content
        )
        self.db.add(response)
        await self.db.commit()

    async def process_next_turn(self, session_id: uuid.UUID) -> str:
        """Invokes the LangGraph to get the AI's next question."""
        state = await self.get_interview_state(session_id)
        
        # Run graph for asking a question
        new_state = await interview_graph.ainvoke(state)
        
        # The latest message from the graph should be the AI's new question
        ai_message = new_state["messages"][-1]
        
        # Save AI response
        await self.save_message(session_id, "ai", ai_message["content"])
        return ai_message["content"]

    async def end_interview_and_evaluate(self, session_id: uuid.UUID) -> InterviewFeedback:
        """Marks interview as completed and runs the evaluation node."""
        state = await self.get_interview_state(session_id)
        state["is_completed"] = True
        
        # Run graph for evaluation
        new_state = await interview_graph.ainvoke(state)
        
        # Save Feedback
        feedback = InterviewFeedback(
            session_id=session_id,
            communication_score=new_state.get("communication_score", 0.0),
            technical_score=new_state.get("technical_score", 0.0),
            detailed_feedback=new_state.get("feedback", "")
        )
        self.db.add(feedback)
        
        # Update Interview Status
        stmt = select(MockInterview).where(MockInterview.id == session_id)
        res = await self.db.execute(stmt)
        interview = res.scalar_one()
        interview.status = "Completed"
        
        await self.db.commit()
        await self.db.refresh(feedback)
        
        return feedback
