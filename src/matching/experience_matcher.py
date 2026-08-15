from src.models.schemas import CandidateProfile, JobDescription


def calculate_experience_score(
    candidate: CandidateProfile,
    job: JobDescription,
) -> float:
    """
    Calculate the candidate's experience score against
    the minimum experience required by the job.

    Returns:
        Experience score from 0 to 100.
    """

    required_years = job.minimum_experience_years
    candidate_years = candidate.experience_years

    # If the JD does not specify experience requirements,
    # experience should not negatively affect the candidate.
    if required_years <= 0:
        return 100.0

    # Candidate meets or exceeds the requirement.
    if candidate_years >= required_years:
        return 100.0

    # Candidate has some relevant experience but is below
    # the required amount.
    if candidate_years > 0:
        score = (candidate_years / required_years) * 100
        return round(score, 2)

    # No explicit professional experience found.
    return 0.0