import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.agent.batch_processor import process_resumes
from src.agent.output_writer import write_csv, write_json
from src.extraction.jd_extractor import parse_job_description


JD_PATH = PROJECT_ROOT / "data" / "job_description" / "job_description.txt"
RESUME_DIRECTORY = PROJECT_ROOT / "data" / "resumes"


def test_batch_processes_10_plus_resumes_without_errors(monkeypatch):
    """The challenge requires 10+ resumes in one run."""
    monkeypatch.setattr(
        "src.scoring.score_calculator.calculate_semantic_similarity",
        lambda resume_text, job_text: 50.0,
    )

    job = parse_job_description(str(JD_PATH))
    results = process_resumes(str(RESUME_DIRECTORY), job)

    assert len(results) >= 10
    assert not any(result.get("error") for result in results)
    assert [result["rank"] for result in results] == list(range(1, len(results) + 1))
    assert all(0 <= float(result["overall_score"]) <= 100 for result in results)
    assert all(result.get("reasoning") for result in results)


def test_outputs_are_written(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "src.scoring.score_calculator.calculate_semantic_similarity",
        lambda resume_text, job_text: 50.0,
    )

    job = parse_job_description(str(JD_PATH))
    results = process_resumes(str(RESUME_DIRECTORY), job)

    csv_path = tmp_path / "ranked_candidates.csv"
    json_path = tmp_path / "ranked_candidates.json"

    write_csv(results, str(csv_path))
    write_json(results, str(json_path))

    assert csv_path.exists()
    assert json_path.exists()
    assert "match_category" in csv_path.read_text(encoding="utf-8").splitlines()[0]
    assert json_path.read_text(encoding="utf-8").startswith("[")
