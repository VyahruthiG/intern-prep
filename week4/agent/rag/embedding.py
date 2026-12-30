import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"

_model = None


def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def embed(texts):
    return get_model().encode(texts, convert_to_numpy=True, show_progress_bar=False)


def cosine_similarity(a, b):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    denominator = np.linalg.norm(a) * np.linalg.norm(b)
    if denominator == 0:
        return 0.0
    return float(np.dot(a, b) / denominator)


def top_matches(query_vector, vectors, k=3):
    scores = [cosine_similarity(query_vector, vector) for vector in vectors]
    order = sorted(range(len(scores)), key=lambda index: scores[index], reverse=True)
    return [(index, scores[index]) for index in order[:k]]