from pathlib import Path

from .docx_parser import extract_text_from_docx
from .pdf_parser import extract_text_from_pdf
from .text_parser import extract_text_from_txt


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def extract_resume_text(file_path: str) -> str:
    """
    Extract text from a resume based on its file extension.

    Supported formats:
        - PDF
        - DOCX
        - TXT

    Args:
        file_path: Path to the resume file.

    Returns:
        Extracted resume text.

    Raises:
        FileNotFoundError: If the resume does not exist.
        ValueError: If the file format is unsupported.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Resume file not found: {file_path}")

    extension = path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported resume format: {extension}. "
            f"Supported formats: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
        )

    if extension == ".pdf":
        return extract_text_from_pdf(str(path))

    if extension == ".docx":
        return extract_text_from_docx(str(path))

    if extension == ".txt":
        return extract_text_from_txt(str(path))

    raise ValueError(f"Unsupported resume format: {extension}")