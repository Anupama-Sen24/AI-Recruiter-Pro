import uuid
from loguru import logger

try:
    from aiortc import RTCPeerConnection, RTCSessionDescription
    from app.services.media.audio_pipeline import InterviewAudioTrack
    webrtc_available = True
except (ImportError, ModuleNotFoundError):
    webrtc_available = False

class WebRTCService:
    def __init__(self):
        self.pcs = set()

    async def handle_offer(self, session_id: uuid.UUID, offer: dict) -> dict:
        if not webrtc_available:
            raise RuntimeError("WebRTC dependencies are not installed.")
        """
        Handles the incoming WebRTC SDP offer from the browser.
        Sets up the RTCPeerConnection and the InterviewAudioTrack.
        Returns the SDP answer.
        """
        pc = RTCPeerConnection()
        self.pcs.add(pc)

        @pc.on("connectionstatechange")
        async def on_connectionstatechange():
            logger.info(f"WebRTC Connection state is {pc.connectionState}")
            if pc.connectionState == "failed" or pc.connectionState == "closed":
                self.pcs.discard(pc)

        @pc.on("track")
        def on_track(track):
            logger.info(f"Track {track.kind} received")
            
            if track.kind == "audio":
                # Wrap the incoming track with our AI pipeline
                ai_audio_track = InterviewAudioTrack(track, session_id)
                pc.addTrack(ai_audio_track)
            elif track.kind == "video":
                # For video, we just consume it or we could return a static avatar.
                # Returning the same track creates an echo. We will not add a video track back 
                # unless we have an avatar generation stream.
                pass

            @track.on("ended")
            async def on_ended():
                logger.info(f"Track {track.kind} ended")

        # Set remote description (offer)
        sdp_offer = RTCSessionDescription(sdp=offer["sdp"], type=offer["type"])
        await pc.setRemoteDescription(sdp_offer)

        # Create answer
        answer = await pc.createAnswer()
        await pc.setLocalDescription(answer)

        return {
            "sdp": pc.localDescription.sdp,
            "type": pc.localDescription.type
        }

webrtc_manager = WebRTCService()
