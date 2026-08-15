from pathlib import Path


def extract_text_from_txt(file_path: str) -> str:
    """
    Extract text from a TXT resume.

    Args:
        file_path: Path to the TXT file.

    Returns:
        Extracted text as a string.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"TXT file not found: {file_path}")

    if path.suffix.lower() != ".txt":
        raise ValueError(f"Expected a TXT file, got: {path.suffix}")

    return path.read_text(encoding="utf-8").strip()