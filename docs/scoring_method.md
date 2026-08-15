# Scoring Method

The screening score is deterministic and combines four normalized components.

```text
Overall Score =
    Skills     × 0.40
  + Experience × 0.30
  + Semantic   × 0.20
  + Education  × 0.10
```

## Components

- **Skills (40%)** — percentage of required JD skills matched by the candidate.
- **Experience (30%)** — compares extracted candidate experience with the JD minimum.
- **Semantic (20%)** — compares the full resume and JD using Sentence Transformers.
- **Education (10%)** — checks whether the candidate has a bachelor's or master's level qualification when the JD requires one.

## Semantic similarity

Model: `all-MiniLM-L6-v2` from Sentence Transformers.

The complete resume and complete job description are converted to normalized embeddings. Cosine similarity is converted to a 0–100 score.

```text
resume text → embedding ┐
                       ├→ cosine similarity → semantic score (0–100)
JD text     → embedding ┘
```

## Match categories

- **Strong Match:** score >= 70
- **Moderate Match:** 40 <= score < 70
- **Low Match:** score < 40

The ranking is descending by overall score.
