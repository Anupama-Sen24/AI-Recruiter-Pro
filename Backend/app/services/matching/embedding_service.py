"""
Embedding Service for Semantic Matching.
Uses Sentence Transformers (all-MiniLM-L6-v2) to generate 384-dimensional dense vectors.
"""
from typing import List
import numpy as np
from sentence_transformers import SentenceTransformer
from loguru import logger

# Initialize model globally to keep it in memory
_MODEL_NAME = "all-MiniLM-L6-v2"
_model = None

def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        logger.info(f"Loading SentenceTransformer model: {_MODEL_NAME}")
        _model = SentenceTransformer(_MODEL_NAME)
    return _model

class EmbeddingService:
    def __init__(self):
        self.model = get_model()

    def generate_embedding(self, text: str) -> List[float]:
        """
        Generates a 384-dimensional dense vector for the given text.
        """
        if not text or not text.strip():
            return [0.0] * 384
            
        logger.debug(f"Generating embedding for text of length {len(text)}")
        # Encode returns a numpy array, we convert to list for PostgreSQL storage
        vector = self.model.encode(text, convert_to_numpy=True)
        return vector.tolist()

    @staticmethod
    def compute_cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
        """
        Computes the cosine similarity between two vectors.
        Returns a float between -1.0 and 1.0.
        """
        v1 = np.array(vec1)
        v2 = np.array(vec2)
        
        # Prevent division by zero
        norm1 = np.linalg.norm(v1)
        norm2 = np.linalg.norm(v2)
        if norm1 == 0 or norm2 == 0:
            return 0.0
            
        return float(np.dot(v1, v2) / (norm1 * norm2))

    def calculate_match_percentage(self, vec1: List[float], vec2: List[float]) -> float:
        """
        Calculates a 0-100 percentage score from cosine similarity.
        Cosine similarity ranges from -1 to 1, but practically for these embeddings,
        scores are usually between 0 and 1.
        """
        similarity = self.compute_cosine_similarity(vec1, vec2)
        # Normalize from [-1, 1] to [0, 1] then scale to 100
        # For standard text retrieval, max(0, sim) is often sufficient since negative sim is rare
        percentage = max(0.0, similarity) * 100.0
        return round(percentage, 2)
