import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.parsers import extract_resume_text


def test_sample_pdf_docx_and_txt_are_supported():
    resume_dir = PROJECT_ROOT / "data" / "resumes"
    files = list(resume_dir.glob("*.pdf")) + list(resume_dir.glob("*.docx")) + list(resume_dir.glob("*.txt"))

    assert any(path.suffix.lower() == ".pdf" for path in files)
    assert any(path.suffix.lower() == ".docx" for path in files)
    assert any(path.suffix.lower() == ".txt" for path in files)

    for path in files:
        text = extract_resume_text(str(path))
        assert isinstance(text, str)
        assert text.strip(), f"No text extracted from {path.name}"
