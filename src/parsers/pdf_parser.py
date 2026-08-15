from pathlib import Path
import pymupdf


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract text from a PDF resume.

    Args:
        file_path: Path to the PDF file.

    Returns:
        Extracted text as a string.
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"PDF file not found: {file_path}")

    if path.suffix.lower() != ".pdf":
        raise ValueError(f"Expected a PDF file, got: {path.suffix}")

    document = pymupdf.open(path)

    try:
        pages = []

        for page in document:
            text = page.get_text("text")

            if text:
                pages.append(text)

        return "\n".join(pages).strip()

    finally:
        document.close()