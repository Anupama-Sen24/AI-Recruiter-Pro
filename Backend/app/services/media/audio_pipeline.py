import asyncio
import uuid
import numpy as np
from loguru import logger

try:
    from aiortc import MediaStreamTrack
    from av import AudioFrame
    aiortc_available = True
except (ImportError, ModuleNotFoundError):
    aiortc_available = False
    class MediaStreamTrack:
        pass
    class AudioFrame:
        pass

from app.services.media.stt_service import STTService
from app.services.media.tts_service import TTSService
from app.services.interview.interview_service import InterviewService
from app.db.session import async_session_maker

class InterviewAudioTrack(MediaStreamTrack):
    """
    A WebRTC MediaStreamTrack that receives audio from the candidate,
    transcribes it, gets an AI response, and plays the TTS audio back.
    """
    kind = "audio"

    def __init__(self, track: MediaStreamTrack, session_id: uuid.UUID):
        if not aiortc_available:
            raise RuntimeError("aiortc or av library is not installed.")
        super().__init__()
        self.track = track
        self.session_id = session_id
        
        self.stt_service = STTService()
        self.tts_service = TTSService()
        
        self.audio_buffer = []
        self.silence_threshold = 50  # Frames of silence to trigger transcription
        self.silence_counter = 0
        
        self.output_queue = asyncio.Queue()
        self.is_processing = False

    async def _process_speech(self, audio_data: np.ndarray):
        """Processes the spoken audio and queues the AI response."""
        self.is_processing = True
        try:
            # 1. Transcribe (STT)
            text = self.stt_service.transcribe(audio_data)
            
            if text and len(text.strip()) > 2:
                # 2. Get AI Response
                async with async_session_maker() as db:
                    interview_service = InterviewService(db)
                    
                    # Save Candidate Text
                    await interview_service.save_message(self.session_id, "candidate", text)
                    
                    # Generate AI Response
                    ai_text = await interview_service.process_next_turn(self.session_id)
                
                # 3. Synthesize Speech (TTS)
                audio_array = self.tts_service.synthesize(ai_text)
                
                # Queue the audio for playback
                # We need to chunk it into AV frames
                self.output_queue.put_nowait(audio_array)
        except Exception as e:
            logger.error(f"Error processing speech pipeline: {e}")
        finally:
            self.is_processing = False

    async def recv(self):
        """
        Receives an audio frame from the candidate or plays back the AI.
        aiortc calls this continuously.
        """
        try:
            # 1. Get incoming frame from candidate
            frame = await self.track.recv()
            
            # Convert frame to numpy for analysis
            frame_array = frame.to_ndarray()
            
            if not self.is_processing:
                # Simple energy-based VAD (Voice Activity Detection)
                energy = np.sum(frame_array ** 2) / frame_array.size
                
                if energy > 0.001:  # Speaking
                    self.audio_buffer.append(frame_array)
                    self.silence_counter = 0
                elif len(self.audio_buffer) > 0:  # Silent, but buffer has data
                    self.silence_counter += 1
                    if self.silence_counter > self.silence_threshold:
                        # Candidate stopped speaking, trigger processing
                        full_audio = np.concatenate(self.audio_buffer, axis=1).flatten()
                        self.audio_buffer = []
                        self.silence_counter = 0
                        # Run processing in background so we don't block recv
                        asyncio.create_task(self._process_speech(full_audio))

            # 2. Check if we have AI audio to play back
            if not self.output_queue.empty():
                ai_audio = self.output_queue.get_nowait()
                # Create a new AudioFrame from the TTS numpy array
                # Ensure it matches the requested sample rate/format
                new_frame = AudioFrame.from_ndarray(ai_audio.reshape(1, -1), format='flt', layout='mono')
                new_frame.sample_rate = 22050
                new_frame.pts = frame.pts
                new_frame.time_base = frame.time_base
                return new_frame

            # If no AI audio, return silence or echo
            # To prevent echoing, we return an empty frame
            empty_frame = AudioFrame(format='s16', layout='mono', samples=frame.samples)
            empty_frame.sample_rate = frame.sample_rate
            empty_frame.pts = frame.pts
            empty_frame.time_base = frame.time_base
            return empty_frame
            
        except Exception as e:
            logger.error(f"Error in Audio Pipeline recv: {e}")
            raise
