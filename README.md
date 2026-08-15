# AI Resume Screening Agent

AI-powered candidate screening and ranking agent for the Rooman 24-Hour AI Agent Challenge.

The agent takes one Job Description and a batch of resumes, extracts structured candidate information, computes relevance using deterministic matching plus NLP semantic similarity, ranks candidates, and produces explainable screening results in the UI, CSV, and JSON.

## Challenge alignment

Selected agent: **Resume Screening Agent (Intermediate)**

The implementation covers the expected capabilities:

- Parse PDF, DOCX and TXT resumes.
- Extract skills, experience and education.
- Compute relevance against a Job Description using NLP similarity.
- Rank candidates into an ordered scored shortlist with reasoning.
- Process 10+ resumes in a single run.
- Export ranked results as CSV and JSON.
- Document the scoring method and design trade-offs.

## Architecture

See [`docs/architecture.md`](docs/architecture.md).

```text
JD + 10+ resumes
      ↓
PDF / DOCX / TXT parsing
      ↓
Candidate profile extraction
      ↓
Skills + Experience + Education matching
      ↓
Sentence Transformer semantic similarity
      ↓
Weighted score
      ↓
Candidate ranking
      ↓
Reasoning + CSV + JSON + dashboard
```

## NLP model

The semantic component uses:

- Model: `all-MiniLM-L6-v2`
- Library: Sentence Transformers
- Similarity: cosine similarity
- Output: 0–100 semantic score

The model compares the complete resume text with the complete Job Description text. See [`docs/scoring_method.md`](docs/scoring_method.md).

## Scoring

```text
Overall = (Skills × 0.40)
        + (Experience × 0.30)
        + (Semantic × 0.20)
        + (Education × 0.10)
```

Match categories:

- Strong Match: >= 70
- Moderate Match: 40–69.99
- Low Match: < 40

## Project structure

```text
resume-screening-agent/
├── app.py
├── requirements.txt
├── .env.example
├── README.md
├── docs/
│   ├── architecture.md
│   └── scoring_method.md
├── data/
│   ├── job_description/
│   │   └── job_description.txt
│   └── resumes/
│       └── sample PDF/DOCX/TXT resumes
├── src/
│   ├── agent/
│   │   ├── batch_processor.py
│   │   └── output_writer.py
│   ├── extraction/
│   ├── matching/
│   ├── models/
│   ├── parsers/
│   ├── ranking/
│   ├── reasoning/
│   └── scoring/
└── tests/
```

## Requirements

- Python 3.10+
- Internet access on the first run so Sentence Transformers can download `all-MiniLM-L6-v2` if it is not cached.

## Installation

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

No external API key is required by the current implementation. `.env.example` is included for clarity.

## Run the agent

```bash
streamlit run app.py
```

Open the local Streamlit URL shown in the terminal.

## End-to-end usage

1. Upload a TXT Job Description.
2. Upload 10 or more resumes in PDF, DOCX, or TXT format.
3. Click **Run AI Screening**.
4. The agent parses every resume.
5. Candidate profiles are extracted.
6. Skills, experience and education are matched.
7. Semantic similarity is calculated.
8. The weighted overall score is calculated.
9. Candidates are ranked from highest to lowest score.
10. Strengths, gaps and an AI assessment are generated.
11. Download the ranked CSV and JSON results.

The UI can also run with fewer than 10 files for quick development tests, but the challenge acceptance test should use **10+ resumes in a single run**.

## Input formats

### Job Description

Current parser expects a `.txt` file with sections such as:

```text
Job Title: Machine Learning Engineer

Required Skills:
- Python
- Machine Learning
- Natural Language Processing (NLP)

Preferred Skills:
- AWS
- FastAPI

Experience:
- Minimum 3 years of relevant experience.

Education:
- Bachelor's or Master's degree ...
```

### Resumes

Supported extensions:

- `.pdf`
- `.docx`
- `.txt`

## Output

### CSV

The ranked CSV contains:

- rank
- candidate_id
- candidate_name
- resume_filename
- overall_score
- skill_score
- experience_score
- education_score
- semantic_score
- match_category
- matched_skills
- missing_skills
- strengths
- gaps
- assessment
- reasoning

### JSON

The JSON preserves structured lists and detailed reasoning for each candidate.

## Testing

See [`docs/test_plan.md`](docs/test_plan.md) for the challenge acceptance test plan.

Run:

```bash
pytest -q
```

The tests cover parsing, scoring/ranking behavior, batch handling, exports and reasoning. The batch test mocks semantic inference so unit tests do not require a network download.

## 10+ resume acceptance test

The included sample data contains at least 10 resumes across PDF, DOCX and TXT formats.

Run the Streamlit UI and upload all sample resumes together. The expected result is:

```text
Candidates >= 10
Rank 1 ... Rank N
CSV available
JSON available
Every candidate has a score and reasoning
```

## Design decisions and trade-offs

### Why combine rules and semantic similarity?

Structured matching is easy to inspect and explain. Semantic similarity helps identify broader textual relevance that exact keyword matching can miss. Combining both provides a more balanced screening signal.

### Why use `all-MiniLM-L6-v2`?

It is small enough for a practical challenge demo while providing useful sentence-level semantic embeddings. A larger generative model was not necessary for every candidate because the scoring logic is deterministic.

### Why deterministic weights?

Fixed weights make results reproducible and easy for a reviewer to understand.

## Limitations

- PDF extraction depends on the document having a usable text layer.
- Skill extraction uses a maintained skill and alias vocabulary.
- Experience extraction is heuristic and may miss unusual formats.
- Semantic similarity measures textual relevance; it does not prove proficiency.
- The system is a screening aid and should not be the sole basis for a hiring decision.

## Reproducibility

The project is designed so a reviewer can clone the repository, install the pinned dependency ranges, run Streamlit, use the included Job Description and sample resumes, and reproduce the ranking workflow.

## Submission checklist

- [ ] Public GitHub repository
- [ ] All challenge-window code committed
- [ ] README complete
- [ ] 10+ resume batch tested
- [ ] PDF/DOCX/TXT tested
- [ ] CSV verified
- [ ] JSON verified
- [ ] `pytest -q` passes
- [ ] No API keys committed
- [ ] Sample input/output included
