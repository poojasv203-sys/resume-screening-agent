# Architecture

```text
Job Description + 10+ Resumes
              |
              v
       Document Parsers
       PDF / DOCX / TXT
              |
              v
     Candidate Profile Extraction
       /       |        \
   Skills  Experience  Education
       \       |        /
              v
      Matching + NLP Similarity
              |
              v
        Score Calculator
              |
              v
           Ranker
              |
       +------+------+
       |             |
       v             v
   AI Reasoning   CSV / JSON
       |
       v
   Streamlit Dashboard
```

The agent is intentionally deterministic at the scoring layer so a reviewer
can reproduce the same ranking from the same inputs.


## Reasoning

Candidate strengths, gaps, match category and assessment are generated deterministically from the component scores and matched/missing skills. A separate generative LLM is not required for the current implementation.
