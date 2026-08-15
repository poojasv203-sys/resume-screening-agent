from functools import lru_cache

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


MODEL_NAME = "all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def load_embedding_model() -> SentenceTransformer:
    """
    Load the sentence-transformer model once and reuse it.

    Returns:
        Loaded SentenceTransformer model.
    """
    return SentenceTransformer(MODEL_NAME)


def calculate_semantic_similarity(
    resume_text: str,
    job_description_text: str,
) -> float:
    """
    Calculate semantic similarity between a resume and a
    job description using Sentence Transformers.

    Returns:
        Similarity score from 0 to 100.
    """

    if not resume_text or not resume_text.strip():
        return 0.0

    if not job_description_text or not job_description_text.strip():
        return 0.0

    model = load_embedding_model()

    resume_embedding = model.encode(
        [resume_text],
        normalize_embeddings=True,
    )

    jd_embedding = model.encode(
        [job_description_text],
        normalize_embeddings=True,
    )

    similarity = cosine_similarity(
        resume_embedding,
        jd_embedding,
    )[0][0]

    # Convert 0-1 similarity to 0-100 score.
    score = max(0.0, min(1.0, float(similarity))) * 100

    return round(score, 2)