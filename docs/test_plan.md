# Challenge Acceptance Test Plan

## Test 1 — 10+ batch

Upload the Job Description and all files in `data/resumes/`.
Expected: 10+ candidates are processed in one run, each receives a score and rank, and no candidate has a processing error.

## Test 2 — Format coverage

Include at least one PDF, one DOCX and one TXT resume.
Expected: all three formats are parsed and screened.

## Test 3 — Ranking

Expected: candidate rank 1 has the highest overall score and ranks are consecutive.

## Test 4 — Reasoning

Open a candidate and verify:
- matched skills
- missing skills
- strengths
- gaps
- assessment
- detailed score explanation

## Test 5 — Export

Download CSV and JSON after screening.
Expected: both files contain the ranked candidates and component scores.

## Test 6 — Fresh installation

From a clean Python environment:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then repeat Test 1.
