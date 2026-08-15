import re

from src.models.schemas import CandidateProfile, JobDescription


def calculate_education_score(
    candidate: CandidateProfile,
    job: JobDescription,
) -> float:
    """
    Calculate an education relevance score from 0 to 100.

    The score checks whether the candidate has a bachelor's
    or master's level qualification when the JD requires one.

    This is a baseline deterministic matcher. Semantic education
    matching will be improved later if needed.
    """

    if not job.education_requirements:
        return 100.0

    if not candidate.education:
        return 0.0

    candidate_education = " ".join(
        education.degree
        for education in candidate.education
    ).lower()

    # Bachelor's-level qualification
    has_bachelors = bool(
        re.search(
            r"\bbachelor\b|\bbca\b|\bbba\b|\bbsc\b|\bbtech\b|\bb\.tech\b",
            candidate_education,
        )
    )

    # Master's-level qualification
    has_masters = bool(
        re.search(
            r"\bmaster\b|\bmca\b|\bmba\b|\bmsc\b|\bm\.sc\b|\bmtech\b|\bm\.tech\b",
            candidate_education,
        )
    )

    # The current JD accepts Bachelor's OR Master's.
    if has_bachelors or has_masters:
        return 100.0

    return 0.0