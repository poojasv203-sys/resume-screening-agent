import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.reasoning.reason_generator import generate_candidate_reasoning


def test_reasoning_contains_strengths_gaps_and_assessment():
    result = generate_candidate_reasoning(
        {
            "candidate_name": "POOJA S V",
            "overall_score": 31.86,
            "skill_score": 33.33,
            "experience_score": 0.0,
            "semantic_score": 42.63,
            "education_score": 100.0,
            "matched_skills": ["Python", "SQL"],
            "missing_skills": ["Machine Learning", "NLP"],
        }
    )

    assert result["strengths"]
    assert result["gaps"]
    assert result["assessment"].startswith("Low match")
    assert "31.86/100" in result["reasoning"]


def test_reasoning_thresholds_match_dashboard_categories():
    strong = generate_candidate_reasoning({"candidate_name": "A", "overall_score": 70})
    moderate = generate_candidate_reasoning({"candidate_name": "B", "overall_score": 40})
    low = generate_candidate_reasoning({"candidate_name": "C", "overall_score": 39.99})

    assert strong["assessment"].startswith("Strong match")
    assert moderate["assessment"].startswith("Moderate match")
    assert low["assessment"].startswith("Low match")
