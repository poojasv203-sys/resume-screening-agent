import re
from pathlib import Path

from src.models.schemas import JobDescription


def _extract_section(text: str, section_name: str, next_sections: list[str]) -> str:
    """
    Extract the text belonging to a named JD section.
    """

    pattern = rf"(?im)^{re.escape(section_name)}\s*:\s*$"

    match = re.search(pattern, text)

    if not match:
        return ""

    start = match.end()

    end = len(text)

    for next_section in next_sections:
        next_pattern = rf"(?im)^{re.escape(next_section)}\s*:\s*$"
        next_match = re.search(next_pattern, text[start:])

        if next_match:
            end = min(end, start + next_match.start())

    return text[start:end].strip()


def _extract_bullet_items(section_text: str) -> list[str]:
    """
    Extract bullet-point items from a JD section.
    """

    if not section_text:
        return []

    items = []

    for line in section_text.splitlines():
        line = line.strip()

        if not line:
            continue

        line = re.sub(r"^[-•*]\s*", "", line).strip()

        if line:
            items.append(line)

    return items


def _extract_required_skills(text: str) -> list[str]:
    """
    Extract required skills from the Required Skills section.
    """

    section = _extract_section(
        text,
        "Required Skills",
        [
            "Preferred Skills",
            "Experience",
            "Education",
            "Responsibilities",
        ],
    )

    return _extract_bullet_items(section)


def _extract_preferred_skills(text: str) -> list[str]:
    """
    Extract preferred skills from the Preferred Skills section.
    """

    section = _extract_section(
        text,
        "Preferred Skills",
        [
            "Experience",
            "Education",
            "Responsibilities",
        ],
    )

    return _extract_bullet_items(section)


def _extract_minimum_experience(text: str) -> float:
    """
    Extract minimum required years of experience.
    """

    experience_section = _extract_section(
        text,
        "Experience",
        [
            "Education",
            "Responsibilities",
        ],
    )

    match = re.search(
        r"minimum\s+(\d+(?:\.\d+)?)\s*\+?\s*years?",
        experience_section,
        flags=re.IGNORECASE,
    )

    if match:
        return float(match.group(1))

    return 0.0


def _extract_education_requirements(text: str) -> list[str]:
    """
    Extract education requirements from the Education section.

    Consecutive lines belonging to the same requirement are
    combined into a single requirement.
    """

    section = _extract_section(
        text,
        "Education",
        [
            "Responsibilities",
        ],
    )

    if not section:
        return []

    lines = [
        re.sub(r"^[-•*]\s*", "", line.strip())
        for line in section.splitlines()
        if line.strip()
    ]

    if not lines:
        return []

    # Combine wrapped lines into one education requirement.
    combined_requirement = " ".join(lines)

    return [combined_requirement]
    

def parse_job_description(file_path: str) -> JobDescription:
    """
    Parse a Job Description text file into a JobDescription object.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Job description not found: {file_path}")

    if path.suffix.lower() != ".txt":
        raise ValueError(
            f"Expected a TXT job description, got: {path.suffix}"
        )

    text = path.read_text(encoding="utf-8").strip()

    if not text:
        raise ValueError("Job description is empty.")

    job_title_match = re.search(
        r"(?im)^Job Title:\s*(.+)$",
        text,
    )

    job_title = (
        job_title_match.group(1).strip()
        if job_title_match
        else None
    )

    return JobDescription(
        job_title=job_title,
        required_skills=_extract_required_skills(text),
        preferred_skills=_extract_preferred_skills(text),
        minimum_experience_years=_extract_minimum_experience(text),
        education_requirements=_extract_education_requirements(text),
        raw_text=text,
    )