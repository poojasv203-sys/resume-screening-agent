from typing import Dict, List


def generate_candidate_reasoning(
    screening_result: Dict,
) -> Dict:
    """
    Generate a human-readable explanation for a candidate's
    screening result.

    The explanation is based only on the screening results and
    does not invent candidate information.
    """

    candidate_name = screening_result.get(
        "candidate_name",
        "Unknown Candidate",
    )

    overall_score = screening_result.get(
        "overall_score",
        0.0,
    )

    matched_skills: List[str] = screening_result.get(
        "matched_skills",
        [],
    )

    missing_skills: List[str] = screening_result.get(
        "missing_skills",
        [],
    )

    skill_score = screening_result.get(
        "skill_score",
        0.0,
    )

    experience_score = screening_result.get(
        "experience_score",
        0.0,
    )

    education_score = screening_result.get(
        "education_score",
        0.0,
    )

    semantic_score = screening_result.get(
        "semantic_score",
        0.0,
    )

    # ---------------------------------------------------------------
    # Strengths
    # ---------------------------------------------------------------

    strengths = []

    if matched_skills:
        strengths.append(
            "Matches required skills: "
            + ", ".join(matched_skills)
        )

    if education_score >= 100:
        strengths.append(
            "Meets the education requirement."
        )
    elif education_score > 0:
        strengths.append(
            "Partially matches the education requirement."
        )

    if experience_score >= 100:
        strengths.append(
            "Meets or exceeds the required experience."
        )
    elif experience_score > 0:
        strengths.append(
            "Has some relevant experience, "
            "but below the required level."
        )

    if semantic_score >= 70:
        strengths.append(
            "Strong semantic relevance to the job description."
        )
    elif semantic_score >= 50:
        strengths.append(
            "Moderate semantic relevance to the job description."
        )

    # ---------------------------------------------------------------
    # Gaps
    # ---------------------------------------------------------------

    gaps = []

    if missing_skills:
        gaps.append(
            "Missing required skills: "
            + ", ".join(missing_skills)
        )

    if experience_score == 0:
        gaps.append(
            "No explicit professional experience "
            "matching the required experience was identified."
        )

    if education_score == 0:
        gaps.append(
            "Education requirement was not identified as met."
        )

    # ---------------------------------------------------------------
    # Overall assessment
    # ---------------------------------------------------------------

    if overall_score >= 70:
        assessment = (
            "Strong match. The candidate appears highly relevant "
            "to the job requirements."
        )

    elif overall_score >= 40:
        assessment = (
            "Moderate match. The candidate has relevant "
            "qualifications but also has notable gaps."
        )

    else:
        assessment = (
            "Low match. The candidate has some relevant "
            "qualifications but significant requirements are missing."
        )

    # ---------------------------------------------------------------
    # Detailed reasoning
    # ---------------------------------------------------------------

    reasoning = (
        f"{candidate_name} received an overall score of "
        f"{overall_score:.2f}/100. "
        f"The score is based on required skills "
        f"({skill_score:.2f}), experience "
        f"({experience_score:.2f}), education "
        f"({education_score:.2f}), and semantic relevance "
        f"({semantic_score:.2f}). "
        f"{assessment}"
    )

    return {
        "candidate_name": candidate_name,
        "overall_score": overall_score,
        "strengths": strengths,
        "gaps": gaps,
        "assessment": assessment,
        "reasoning": reasoning,
    }