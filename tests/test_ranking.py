import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.ranking.ranker import rank_candidates


def test_candidates_are_ranked_descending():
    results = [
        {"candidate_id": "1", "candidate_name": "Low", "overall_score": 31.86},
        {"candidate_id": "2", "candidate_name": "High", "overall_score": 78.50},
        {"candidate_id": "3", "candidate_name": "Medium", "overall_score": 62.25},
    ]

    ranked = rank_candidates(results)

    assert [r["candidate_name"] for r in ranked] == ["High", "Medium", "Low"]
    assert [r["rank"] for r in ranked] == [1, 2, 3]
