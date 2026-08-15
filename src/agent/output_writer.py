import csv
import json
from pathlib import Path
from typing import Dict, List


def write_csv(
    results: List[Dict],
    output_path: str,
) -> None:
    """
    Write ranked resume screening results to a CSV file.

    The CSV contains:
        - Candidate information
        - Overall score
        - Component scores
        - Matched skills
        - Missing skills
        - Strengths
        - Gaps
        - Assessment
        - Detailed reasoning
    """

    path = Path(output_path)

    # Create the output directory if it doesn't exist.
    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    fieldnames = [
        "rank",
        "candidate_id",
        "candidate_name",
        "resume_filename",
        "overall_score",
        "skill_score",
        "experience_score",
        "education_score",
        "semantic_score",
        "match_category",
        "matched_skills",
        "missing_skills",
        "strengths",
        "gaps",
        "assessment",
        "reasoning",
        "error",
    ]

    with path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
            extrasaction="ignore",
        )

        writer.writeheader()

        for result in results:

            # Make a copy so we don't modify the original
            # screening result.
            row = result.copy()

            # Convert lists into CSV-friendly strings.
            row["matched_skills"] = ", ".join(
                row.get("matched_skills", [])
            )

            row["missing_skills"] = ", ".join(
                row.get("missing_skills", [])
            )

            row["strengths"] = " | ".join(
                row.get("strengths", [])
            )

            row["gaps"] = " | ".join(
                row.get("gaps", [])
            )

            writer.writerow(row)


def write_json(
    results: List[Dict],
    output_path: str,
) -> None:
    """
    Write ranked resume screening results to a JSON file.

    JSON preserves the structured format, including:
        - matched_skills as a list
        - missing_skills as a list
        - strengths as a list
        - gaps as a list
        - assessment
        - detailed reasoning
    """

    path = Path(output_path)

    # Create the output directory if it doesn't exist.
    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with path.open(
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            results,
            file,
            indent=2,
            ensure_ascii=False,
        )