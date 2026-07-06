import uuid
from fastapi import APIRouter, Depends, status, HTTPException
from pydantic import BaseModel
from loguru import logger

from app.api.dependencies import get_current_active_user
from app.models.user import User
from app.services.media.webrtc_service import webrtc_manager

router = APIRouter()

class SDPPayload(BaseModel):
    sdp: str
    type: str

class OfferRequest(BaseModel):
    session_id: uuid.UUID
    offer: SDPPayload

class AnswerResponse(BaseModel):
    sdp: str
    type: str

@router.post(
    "/offer",
    response_model=AnswerResponse,
    status_code=status.HTTP_200_OK,
    summary="WebRTC Signaling - Receive Offer",
)
async def webrtc_offer(
    request: OfferRequest,
    current_user: User = Depends(get_current_active_user),
):
    """
    Receives an SDP offer from the browser, sets up the WebRTC PeerConnection
    with the backend audio pipeline (Whisper STT -> LLM -> Coqui TTS), 
    and returns the SDP answer.
    """
    try:
        answer = await webrtc_manager.handle_offer(request.session_id, request.offer.model_dump())
        return answer
    except RuntimeError as e:
        logger.warning(f"WebRTC not available: {e}")
        raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail=str(e))
    except Exception as e:
        logger.error(f"WebRTC Offer failed: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to establish WebRTC connection.")
