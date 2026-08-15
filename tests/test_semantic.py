import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np

from src.matching import semantic_matcher


class FakeModel:
    def encode(self, texts, normalize_embeddings=True):
        if "resume" in texts[0].lower():
            return np.array([[1.0, 0.0]])
        return np.array([[1.0, 0.0]])


def test_semantic_score_is_scaled_to_0_100(monkeypatch):
    monkeypatch.setattr(semantic_matcher, "load_embedding_model", lambda: FakeModel())

    score = semantic_matcher.calculate_semantic_similarity(
        "resume text",
        "job description",
    )

    assert score == 100.0
