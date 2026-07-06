import numpy as np
from loguru import logger

try:
    import whisper
    stt_available = True
except (ImportError, ModuleNotFoundError):
    stt_available = False

_model = None

def get_whisper_model():
    global _model
    if not stt_available:
        raise RuntimeError("Whisper STT library is not installed.")
    if _model is None:
        logger.info("Loading Whisper STT Model (base)...")
        # Load the base model to balance speed and accuracy in real-time
        _model = whisper.load_model("base")
    return _model

class STTService:
    def __init__(self):
        if not stt_available:
            raise RuntimeError("Whisper STT library is not installed.")
        self.model = get_whisper_model()

    def transcribe(self, audio_data: np.ndarray, sample_rate: int = 16000) -> str:
        """
        Transcribes numpy audio array using Whisper.
        Input should be 16kHz mono float32.
        """
        if len(audio_data) == 0:
            return ""
            
        logger.debug(f"Transcribing audio chunk of shape {audio_data.shape}")
        
        # Whisper requires float32 array
        audio_data = audio_data.astype(np.float32)
        
        result = self.model.transcribe(audio_data, fp16=False) # fp16=False to avoid warnings on CPU
        text = result["text"].strip()
        logger.info(f"Transcription result: {text}")
        return text
