from pathlib import Path
from typing import List, Dict

from src.parsers import extract_resume_text
from src.extraction.resume_extractor import extract_candidate_profile
from src.models.schemas import JobDescription
from src.scoring.score_calculator import calculate_overall_score
from src.ranking.ranker import rank_candidates
from src.reasoning.reason_generator import generate_candidate_reasoning

SUPPORTED_RESUME_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".txt",
}


def find_resume_files(resume_directory: str) -> List[Path]:
    """
    Find all supported resume files in a directory.
    """

    directory = Path(resume_directory)

    if not directory.exists():
        raise FileNotFoundError(
            f"Resume directory not found: {resume_directory}"
        )

    files = [
        file
        for file in directory.iterdir()
        if file.is_file()
        and file.suffix.lower() in SUPPORTED_RESUME_EXTENSIONS
    ]

    return sorted(files)


def process_resumes(
    resume_directory: str,
    job: JobDescription,
) -> List[Dict]:
    """
    Process all resumes in a directory against one job description.

    Each resume is:

        parsed
        → converted to CandidateProfile
        → scored
        → added to ranking

    Returns:
        Ranked candidate screening results.
    """

    resume_files = find_resume_files(resume_directory)

    if not resume_files:
        return []

    screening_results = []

    for index, resume_path in enumerate(resume_files, start=1):

        candidate_id = f"candidate_{index:03d}"

        try:
            # -------------------------------------------------------
            # Extract resume text
            # -------------------------------------------------------

            text = extract_resume_text(
                str(resume_path)
            )

            # -------------------------------------------------------
            # Build candidate profile
            # -------------------------------------------------------

            candidate = extract_candidate_profile(
                text,
                candidate_id,
            )

            # -------------------------------------------------------
            # Calculate screening score
            # -------------------------------------------------------

            result = calculate_overall_score(
                candidate,
                job,
            )

            reasoning = generate_candidate_reasoning(result)

            result["strengths"] = reasoning["strengths"]
            result["gaps"] = reasoning["gaps"]
            result["assessment"] = reasoning["assessment"]
            result["reasoning"] = reasoning["reasoning"]

            # Store source filename for traceability.
            result["resume_filename"] = resume_path.name

            screening_results.append(result)

        except Exception as exc:
            # One bad resume should not stop the entire batch.
            screening_results.append(
                {
                    "candidate_id": candidate_id,
                    "candidate_name": resume_path.stem,
                    "resume_filename": resume_path.name,
                    "overall_score": 0.0,
                    "error": str(exc),
                }
            )

    # ---------------------------------------------------------------
    # Rank all candidates
    # ---------------------------------------------------------------

    return rank_candidates(screening_results)