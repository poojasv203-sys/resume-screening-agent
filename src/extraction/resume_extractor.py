import re
from datetime import datetime
from typing import List


# ================================================================
# SKILL EXTRACTION
# ================================================================

SKILL_ALIASES = {
    "python": "Python",
    "java": "Java",
    "c++": "C++",
    "c": "C",
    "html": "HTML",
    "css": "CSS",
    "sql": "SQL",

    "react": "React",
    "react.js": "React",
    "reactjs": "React",

    "node.js": "Node.js",
    "nodejs": "Node.js",

    "express.js": "Express.js",
    "expressjs": "Express.js",

    "mongodb": "MongoDB",

    "machine learning": "Machine Learning",

    "natural language processing": (
        "Natural Language Processing (NLP)"
    ),

    "natural language processing (nlp)": (
        "Natural Language Processing (NLP)"
    ),

    "nlp": "Natural Language Processing (NLP)",

    "scikit-learn": "Scikit-learn",
    "scikit learn": "Scikit-learn",

    "pytorch": "PyTorch",
    "tensorflow": "TensorFlow",

    "aws": "AWS",
    "fastapi": "FastAPI",
    "docker": "Docker",
    "kubernetes": "Kubernetes",

    "hugging face": "Hugging Face",
    "hugging face transformers": "Hugging Face Transformers",

    "generative ai": "Generative AI",

    "opencv": "OpenCV",
    "pandas": "Pandas",
    "numpy": "NumPy",

    "xgboost": "XGBoost",
    "keras": "Keras",

    "git": "Git",
    "github": "GitHub",
}


def normalize_skill(skill: str) -> str:
    """
    Normalize a skill name.
    """

    cleaned = skill.strip().lower()

    cleaned = re.sub(
        r"\s+",
        " ",
        cleaned,
    )

    return SKILL_ALIASES.get(
        cleaned,
        skill.strip(),
    )


def extract_skills(text: str) -> List[str]:
    """
    Extract known technical skills from resume text.
    """

    if not text:
        return []

    text_lower = text.lower()

    detected = []

    # Match longer phrases first.
    skills = sorted(
        SKILL_ALIASES.keys(),
        key=len,
        reverse=True,
    )

    for skill in skills:

        pattern = (
            r"(?<![a-z0-9+#])"
            + re.escape(skill)
            + r"(?![a-z0-9+#])"
        )

        if re.search(
            pattern,
            text_lower,
        ):

            normalized = normalize_skill(
                skill
            )

            if normalized not in detected:
                detected.append(
                    normalized
                )

    return detected


# ================================================================
# DATE HELPERS
# ================================================================

def _month_to_number(
    month_name: str,
) -> int:
    """
    Convert month name or abbreviation
    to a month number.
    """

    months = {
        "jan": 1,
        "january": 1,

        "feb": 2,
        "february": 2,

        "mar": 3,
        "march": 3,

        "apr": 4,
        "april": 4,

        "may": 5,

        "jun": 6,
        "june": 6,

        "jul": 7,
        "july": 7,

        "aug": 8,
        "august": 8,

        "sep": 9,
        "sept": 9,
        "september": 9,

        "oct": 10,
        "october": 10,

        "nov": 11,
        "november": 11,

        "dec": 12,
        "december": 12,
    }

    return months.get(
        month_name.lower(),
        1,
    )


def _parse_date_part(
    value: str,
    is_start: bool = True,
):
    """
    Parse a date expression.

    Supported:

        15/02/2025
        27/04/2025
        Feb 2026
        May 2026
        2022
        Present
        Current

    Returns:

        (year, month)

    or:

        None
    """

    value = value.strip().lower()

    now = datetime.now()

    # ------------------------------------------------------------
    # Present / Current
    # ------------------------------------------------------------

    if value in {
        "present",
        "current",
        "now",
        "ongoing",
    }:

        return (
            now.year,
            now.month,
        )

    # ------------------------------------------------------------
    # DD/MM/YYYY
    # DD-MM-YYYY
    # ------------------------------------------------------------

    numeric_match = re.search(
        r"\b(\d{1,2})[/-]"
        r"(\d{1,2})[/-]"
        r"(\d{4})\b",
        value,
    )

    if numeric_match:

        month = int(
            numeric_match.group(2)
        )

        year = int(
            numeric_match.group(3)
        )

        return (
            year,
            month,
        )

    # ------------------------------------------------------------
    # Month YYYY
    # ------------------------------------------------------------

    month_pattern = (
        r"(?:"
        r"jan(?:uary)?"
        r"|feb(?:ruary)?"
        r"|mar(?:ch)?"
        r"|apr(?:il)?"
        r"|may"
        r"|jun(?:e)?"
        r"|jul(?:y)?"
        r"|aug(?:ust)?"
        r"|sep(?:tember)?"
        r"|oct(?:ober)?"
        r"|nov(?:ember)?"
        r"|dec(?:ember)?"
        r")"
    )

    month_match = re.search(
        rf"\b({month_pattern})"
        rf"\s+(\d{{4}})\b",
        value,
        flags=re.IGNORECASE,
    )

    if month_match:

        month = _month_to_number(
            month_match.group(1)
        )

        year = int(
            month_match.group(2)
        )

        return (
            year,
            month,
        )

    # ------------------------------------------------------------
    # YYYY
    # ------------------------------------------------------------

    year_match = re.search(
        r"\b(?:19|20)\d{2}\b",
        value,
    )

    if year_match:

        year = int(
            year_match.group(0)
        )

        if is_start:
            month = 1
        else:
            month = 12

        return (
            year,
            month,
        )

    return None


# ================================================================
# EXPERIENCE SECTION
# ================================================================

def _extract_experience_section(
    text: str,
) -> str:
    """
    Extract the professional experience section.

    Supported headings:

        EXPERIENCE
        PROFESSIONAL EXPERIENCE
        WORK EXPERIENCE
        EXPERIENCE & TRAINING
        EMPLOYMENT
        INTERNSHIP
        INTERNSHIPS
    """

    if not text:
        return ""

    lines = text.splitlines()

    experience_headings = {
        "professional experience",
        "work experience",
        "experience & training",
        "experience and training",
        "experience",
        "employment",
        "internship",
        "internships",
    }

    stop_headings = {
        "education",
        "skills",
        "key skills",
        "technical skills",
        "projects",
        "project",
        "certifications",
        "certification",
        "achievements",
        "languages",
        "declaration",
        "interests",
    }

    start_index = None

    # ------------------------------------------------------------
    # Find experience heading
    # ------------------------------------------------------------

    for index, line in enumerate(lines):

        normalized = re.sub(
            r"\s+",
            " ",
            line.strip().lower(),
        )

        if normalized in experience_headings:

            start_index = index + 1
            break

    if start_index is None:
        return ""

    # ------------------------------------------------------------
    # Find end of experience section
    # ------------------------------------------------------------

    end_index = len(lines)

    for index in range(
        start_index,
        len(lines),
    ):

        normalized = re.sub(
            r"\s+",
            " ",
            lines[index].strip().lower(),
        )

        if normalized in stop_headings:

            end_index = index
            break

    return "\n".join(
        lines[start_index:end_index]
    )


# ================================================================
# DATE RANGE EXPERIENCE
# ================================================================

def _extract_date_range_durations(
    text: str,
) -> float:
    """
    Calculate experience from employment date ranges.

    Supported:

        15/02/2025 - 27/04/2025
        Feb 2026 - May 2026
        2022 - 2025
        2022 - Present
    """

    if not text:
        return 0.0

    month_pattern = (
        r"(?:"
        r"jan(?:uary)?"
        r"|feb(?:ruary)?"
        r"|mar(?:ch)?"
        r"|apr(?:il)?"
        r"|may"
        r"|jun(?:e)?"
        r"|jul(?:y)?"
        r"|aug(?:ust)?"
        r"|sep(?:tember)?"
        r"|oct(?:ober)?"
        r"|nov(?:ember)?"
        r"|dec(?:ember)?"
        r")"
    )

    patterns = [

        # --------------------------------------------------------
        # DD/MM/YYYY - DD/MM/YYYY
        # --------------------------------------------------------

        (
            r"\b\d{1,2}[/-]"
            r"\d{1,2}[/-]"
            r"\d{4}"
            r"\s*[-–—]\s*"
            r"\d{1,2}[/-]"
            r"\d{1,2}[/-]"
            r"\d{4}\b"
        ),

        # --------------------------------------------------------
        # Month YYYY - Month YYYY
        # --------------------------------------------------------

        (
            rf"\b{month_pattern}"
            rf"\s+\d{{4}}"
            rf"\s*[-–—]\s*"
            rf"(?:"
            rf"{month_pattern}\s+\d{{4}}"
            rf"|present"
            rf"|current"
            rf")\b"
        ),

        # --------------------------------------------------------
        # YYYY - YYYY
        # --------------------------------------------------------

        (
            r"\b(?:19|20)\d{2}"
            r"\s*[-–—]\s*"
            r"(?:"
            r"(?:19|20)\d{2}"
            r"|present"
            r"|current"
            r")\b"
        ),
    ]

    total_months = 0

    detected_ranges = set()

    for pattern in patterns:

        matches = re.finditer(
            pattern,
            text,
            flags=re.IGNORECASE,
        )

        for match in matches:

            date_range = match.group(
                0
            ).strip()

            # Prevent duplicate counting.
            key = date_range.lower()

            if key in detected_ranges:
                continue

            detected_ranges.add(key)

            # Normalize different dash characters.
            normalized = re.sub(
                r"[–—]",
                "-",
                date_range,
            )

            parts = re.split(
                r"\s*-\s*",
                normalized,
                maxsplit=1,
            )

            if len(parts) != 2:
                continue

            start_text = parts[0].strip()
            end_text = parts[1].strip()

            start = _parse_date_part(
                start_text,
                is_start=True,
            )

            end = _parse_date_part(
                end_text,
                is_start=False,
            )

            if start is None:
                continue

            if end is None:
                continue

            start_year, start_month = start
            end_year, end_month = end

            months = (
                (end_year - start_year)
                * 12
                + (end_month - start_month)
            )

            # Ignore invalid ranges.
            if months <= 0:
                continue

            total_months += months

    return round(
        total_months / 12,
        2,
    )


# ================================================================
# EXPERIENCE EXTRACTION
# ================================================================

def extract_experience_years(
    text: str,
) -> float:
    """
    Extract professional experience.

    Handles:

        2 year of work experience
        3 years of professional experience
        5 years of relevant experience

    And:

        15/02/2025 - 27/04/2025
        Feb 2026 - May 2026
        2022 - 2025
        2022 - Present

    General statements such as:

        "club head for 1 year"

    are NOT treated as professional experience.
    """

    if not text or not text.strip():
        return 0.0

    # ------------------------------------------------------------
    # Get professional experience section
    # ------------------------------------------------------------

    experience_section = (
        _extract_experience_section(
            text
        )
    )

    # ------------------------------------------------------------
    # Date-based experience
    # ------------------------------------------------------------

    date_based_experience = 0.0

    if experience_section:

        date_based_experience = (
            _extract_date_range_durations(
                experience_section
            )
        )

    # ------------------------------------------------------------
    # Explicit professional experience
    #
    # IMPORTANT:
    # We require "experience" in the phrase.
    #
    # Therefore:
    #
    # "2 years of work experience"
    #
    # matches.
    #
    # But:
    #
    # "club head for 1 year"
    #
    # does NOT match.
    # ------------------------------------------------------------

    explicit_pattern = (
        r"\b(\d+(?:\.\d+)?)"
        r"\s*\+?\s*years?"
        r"\s+of\s+"
        r"(?:"
        r"professional\s+"
        r"|relevant\s+"
        r"|work\s+"
        r")?"
        r"experience\b"
    )

    explicit_matches = re.findall(
        explicit_pattern,
        text,
        flags=re.IGNORECASE,
    )

    explicit_experience = 0.0

    for value in explicit_matches:

        try:

            years = float(value)

            if years > explicit_experience:
                explicit_experience = years

        except ValueError:
            continue

    # ------------------------------------------------------------
    # Final experience
    # ------------------------------------------------------------

    final_experience = max(
        date_based_experience,
        explicit_experience,
    )

    return round(
        final_experience,
        2,
    )


# ================================================================
# EDUCATION EXTRACTION
# ================================================================

def extract_education(
    text: str,
) -> List[dict]:
    """
    Extract education entries from the resume.

    Returns:

        [
            {
                "degree": "...",
                "field": "...",
                "institution": "...",
                "graduation_year": 2026
            }
        ]
    """

    if not text:
        return []

    lines = text.splitlines()

    education_headings = {
        "education",
        "academic qualification",
        "educational qualification",
    }

    stop_headings = {
        "skills",
        "key skills",
        "technical skills",
        "experience",
        "professional experience",
        "work experience",
        "projects",
        "project",
        "certifications",
        "certification",
        "achievements",
        "languages",
        "declaration",
    }

    start_index = None

    # ------------------------------------------------------------
    # Find education heading
    # ------------------------------------------------------------

    for index, line in enumerate(lines):

        normalized = re.sub(
            r"\s+",
            " ",
            line.strip().lower(),
        )

        if normalized in education_headings:

            start_index = index + 1
            break

    if start_index is None:
        return []

    # ------------------------------------------------------------
    # Find end of education section
    # ------------------------------------------------------------

    end_index = len(lines)

    for index in range(
        start_index,
        len(lines),
    ):

        normalized = re.sub(
            r"\s+",
            " ",
            lines[index].strip().lower(),
        )

        if normalized in stop_headings:

            end_index = index
            break

    section_lines = [
        line.strip()
        for line in lines[
            start_index:end_index
        ]
        if line.strip()
    ]

    # ------------------------------------------------------------
    # Degree keywords
    # ------------------------------------------------------------

    degree_keywords = [
        "mca",
        "master",
        "mba",
        "msc",
        "m.sc",
        "mtech",
        "m.tech",

        "bca",
        "bachelor",
        "bba",
        "bsc",
        "b.sc",
        "btech",
        "b.tech",

        "puc",
        "pre-university",
        "pre university",

        "sslc",
        "10th",
        "12th",
    ]

    results = []

    current_entry = None

    # ------------------------------------------------------------
    # Process education lines
    # ------------------------------------------------------------

    for line in section_lines:

        line_lower = line.lower()

        is_degree_line = any(
            keyword in line_lower
            for keyword in degree_keywords
        )

        if is_degree_line:

            # Save previous entry.
            if current_entry is not None:

                results.append(
                    current_entry
                )

            current_entry = {
                "degree": line,
                "field": None,
                "institution": None,
                "graduation_year": None,
            }

            # Look for year in degree line.
            year_match = re.search(
                r"\b(?:19|20)\d{2}\b",
                line,
            )

            if year_match:

                current_entry[
                    "graduation_year"
                ] = int(
                    year_match.group(0)
                )

        elif current_entry is not None:

            # Look for year.
            year_match = re.search(
                r"\b(?:19|20)\d{2}\b",
                line,
            )

            if year_match:

                current_entry[
                    "graduation_year"
                ] = int(
                    year_match.group(0)
                )

            # Otherwise treat the first following
            # line as institution.
            elif (
                current_entry["institution"]
                is None
            ):

                current_entry[
                    "institution"
                ] = line

    # Save final entry.
    if current_entry is not None:

        results.append(
            current_entry
        )

    return results


# ================================================================
# NAME EXTRACTION
# ================================================================

def extract_name(text: str) -> str:
    """
    Extract the candidate's name from resume text.

    Skips lines that look like:
    - email addresses
    - phone numbers
    - LinkedIn URLs
    - section headings
    - graduation/education information
    - locations
    """

    if not text:
        return "Unknown Candidate"

    lines = [
        re.sub(r"\s+", " ", line.strip())
        for line in text.splitlines()
        if line.strip()
    ]

    if not lines:
        return "Unknown Candidate"

    ignored_exact = {
        "resume",
        "curriculum vitae",
        "cv",
        "profile",
        "professional summary",
        "career objective",
        "summary",
        "education",
        "skills",
        "key skills",
        "technical skills",
        "experience",
        "professional experience",
        "work experience",
        "projects",
        "certifications",
        "achievements",
        "languages",
        "declaration",
    }

    ignored_patterns = [
        r"@",
        r"\+?\d[\d\s().-]{7,}",
        r"https?://",
        r"linkedin",
        r"github",
        r"graduation",
        r"degree",
        r"college",
        r"university",
        r"school",
        r"cgpa",
        r"percentage",
        r"\b\d{4}\b",
    ]

    for line in lines[:15]:

        normalized = line.lower().strip()

        if normalized in ignored_exact:
            continue

        should_skip = False

        for pattern in ignored_patterns:
            if re.search(
                pattern,
                normalized,
                flags=re.IGNORECASE,
            ):
                should_skip = True
                break

        if should_skip:
            continue

        # Avoid very long sentences.
        if len(line) > 60:
            continue

        # A candidate name normally contains alphabetic characters.
        if not re.search(
            r"[A-Za-z]",
            line,
        ):
            continue

        # Remove prefixes if present.
        line = re.sub(
            r"(?i)^(name|candidate)\s*:\s*",
            "",
            line,
        ).strip()

        return line

    return "Unknown Candidate"

# ================================================================
# EMAIL EXTRACTION
# ================================================================

def extract_email(
    text: str,
):
    """
    Extract email address.
    """

    if not text:
        return None

    # Remove invisible Unicode characters
    # sometimes created during PDF extraction.
    cleaned = re.sub(
        r"[\u200b\u200c\u200d\ufeff]",
        "",
        text,
    )

    match = re.search(
        r"\b[A-Za-z0-9._%+-]+"
        r"@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        cleaned,
    )

    if match:

        return match.group(0)

    return None


# ================================================================
# PHONE EXTRACTION
# ================================================================

def extract_phone(
    text: str,
):
    """
    Extract an Indian phone number.
    """

    if not text:
        return None

    match = re.search(
        r"(?<!\d)"
        r"(?:\+91[\s-]?)?"
        r"[6-9]\d{9}"
        r"(?!\d)",
        text,
    )

    if match:

        return match.group(0)

    return None


# ================================================================
# COMPLETE CANDIDATE PROFILE
# ================================================================

def extract_candidate_profile(
    text: str,
    candidate_id: str,
):
    """
    Build a CandidateProfile object.
    """

    from src.models.schemas import CandidateProfile

    return CandidateProfile(
        candidate_id=candidate_id,
        name=extract_name(text),
        email=extract_email(text),
        phone=extract_phone(text),
        skills=extract_skills(text),
        experience_years=extract_experience_years(
            text
        ),
        work_experience=[],
        education=extract_education(
            text
        ),
        raw_text=text,
    )