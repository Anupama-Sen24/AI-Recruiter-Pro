from fastapi import APIRouter

from app.api.v1.endpoints import auth, users, resumes, skills, matching, ranking, gap, summary, interviews, webrtc, copilot

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(resumes.router, prefix="/resumes", tags=["resumes"])
api_router.include_router(skills.router, prefix="/skills", tags=["skills"])
api_router.include_router(matching.router, prefix="/matching", tags=["matching"])
api_router.include_router(ranking.router, prefix="/ranking", tags=["ranking"])
api_router.include_router(gap.router, prefix="/gap", tags=["gap_analysis"])
api_router.include_router(summary.router, prefix="/summary", tags=["summary"])
api_router.include_router(interviews.router, prefix="/interviews", tags=["interviews"])
api_router.include_router(webrtc.router, prefix="/webrtc", tags=["webrtc_media"])
api_router.include_router(copilot.router, prefix="/copilot", tags=["copilot"])
