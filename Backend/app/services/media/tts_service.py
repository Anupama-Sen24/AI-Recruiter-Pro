import io
import torch
import numpy as np
from loguru import logger
import soundfile as sf

try:
    from TTS.api import TTS
    tts_available = True
except (ImportError, ModuleNotFoundError):
    tts_available = False

_model = None

def get_tts_model():
    global _model
    if not tts_available:
        raise RuntimeError("Coqui TTS library is not installed.")
    if _model is None:
        logger.info("Loading Coqui TTS Model...")
        device = "cuda" if torch.cuda.is_available() else "cpu"
        # Using a fast, high-quality, multi-speaker model
        _model = TTS(model_name="tts_models/en/vctk/vits", progress_bar=False).to(device)
    return _model

class TTSService:
    def __init__(self):
        if not tts_available:
            raise RuntimeError("Coqui TTS library is not installed.")
        self.model = get_tts_model()

    def synthesize(self, text: str) -> np.ndarray:
        """
        Converts text to speech and returns the raw audio data as a numpy array (22050 Hz, mono).
        """
        if not text or not text.strip():
            return np.array([])
            
        logger.info(f"Synthesizing speech for text: {text[:50]}...")
        
        # We pick a specific speaker ID for the AI Avatar
        wav = self.model.tts(text=text, speaker="p267")
        
        # Output is typically a list of floats, convert to numpy array
        audio_array = np.array(wav, dtype=np.float32)
        return audio_array
