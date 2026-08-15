from typing import List, Tuple

from src.extraction.resume_extractor import normalize_skill
from src.models.schemas import CandidateProfile, JobDescription


def normalize_for_matching(skill: str) -> str:
    """
    Normalize a skill for comparison.
    """

    skill = skill.strip().lower()

    aliases = {
        "natural language processing (nlp)": "nlp",
        "natural language processing": "nlp",
        "nlp": "nlp",
        "scikit-learn": "scikit-learn",
        "scikit learn": "scikit-learn",
        "pytorch or tensorflow": "pytorch/tensorflow",
        "hugging face transformers": "hugging face",
        "react.js": "react",
        "node.js": "node.js",
        "express.js": "express.js",
    }

    return aliases.get(skill, skill)


def match_skills(
    candidate: CandidateProfile,
    job: JobDescription,
) -> Tuple[List[str], List[str]]:
    """
    Compare candidate skills against the required JD skills.

    Returns:
        matched_skills, missing_skills
    """

    candidate_skills = {
        normalize_for_matching(skill)
        for skill in candidate.skills
    }

    matched_skills = []
    missing_skills = []

    for required_skill in job.required_skills:
        normalized_required = normalize_for_matching(required_skill)

        # Special case:
        # "PyTorch or TensorFlow" means either skill satisfies
        # the requirement.
        if normalized_required == "pytorch/tensorflow":
            has_pytorch = "pytorch" in candidate_skills
            has_tensorflow = "tensorflow" in candidate_skills

            if has_pytorch or has_tensorflow:
                matched_skills.append(required_skill)
            else:
                missing_skills.append(required_skill)

            continue

        if normalized_required in candidate_skills:
            matched_skills.append(required_skill)
        else:
            missing_skills.append(required_skill)

    return matched_skills, missing_skills

def calculate_skill_score(
    matched_skills: List[str],
    required_skills: List[str],
) -> float:
    """
    Calculate the percentage of required skills matched
    by the candidate.

    Returns:
        Skill match score from 0 to 100.
    """

    if not required_skills:
        return 0.0

    score = (
        len(matched_skills)
        / len(required_skills)
    ) * 100

    return round(score, 2)