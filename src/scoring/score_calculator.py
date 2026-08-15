from src.models.schemas import CandidateProfile, JobDescription
from src.matching.skill_matcher import (
    calculate_skill_score,
    match_skills,
)
from src.matching.experience_matcher import (
    calculate_experience_score,
)
from src.matching.education_matcher import (
    calculate_education_score,
)
from src.matching.semantic_matcher import (
    calculate_semantic_similarity,
)


SKILL_WEIGHT = 0.40
EXPERIENCE_WEIGHT = 0.30
SEMANTIC_WEIGHT = 0.20
EDUCATION_WEIGHT = 0.10


def get_match_category(score: float) -> str:
    """Return the challenge-facing match category for a 0-100 score."""
    score = float(score or 0)
    if score >= 70:
        return "Strong Match"
    if score >= 40:
        return "Moderate Match"
    return "Low Match"


def calculate_overall_score(
    candidate: CandidateProfile,
    job: JobDescription,
) -> dict:
    """
    Calculate the complete candidate relevance score.

    Scoring:
        Skills      = 40%
        Experience  = 30%
        Semantic    = 20%
        Education   = 10%

    Returns:
        Dictionary containing component scores and final score.
    """

    matched_skills, missing_skills = match_skills(
        candidate,
        job,
    )

    skill_score = calculate_skill_score(
        matched_skills,
        job.required_skills,
    )

    experience_score = calculate_experience_score(
        candidate,
        job,
    )

    education_score = calculate_education_score(
        candidate,
        job,
    )

    semantic_score = calculate_semantic_similarity(
        candidate.raw_text,
        job.raw_text,
    )

    overall_score = (
        skill_score * SKILL_WEIGHT
        + experience_score * EXPERIENCE_WEIGHT
        + semantic_score * SEMANTIC_WEIGHT
        + education_score * EDUCATION_WEIGHT
    )

    return {
        "candidate_id": candidate.candidate_id,
        "candidate_name": candidate.name,
        "overall_score": round(overall_score, 2),
        "skill_score": skill_score,
        "experience_score": experience_score,
        "semantic_score": semantic_score,
        "education_score": education_score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
    }