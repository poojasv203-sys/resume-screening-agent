import json
import shutil
from pathlib import Path

import pandas as pd
import streamlit as st


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

OUTPUT_DIR = BASE_DIR / "outputs"

JSON_FILE = OUTPUT_DIR / "ranked_candidates.json"
CSV_FILE = OUTPUT_DIR / "ranked_candidates.csv"

JD_DIR = (
    BASE_DIR
    / "data"
    / "job_description"
)

JD_FILE = (
    JD_DIR
    / "job_description.txt"
)

# Temporary directory for resumes uploaded through Streamlit.
# This directory is separate from data/resumes.
UPLOAD_DIR = (
    BASE_DIR
    / "data"
    / "uploads"
)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI Resume Screening Agent",
    page_icon="📄",
    layout="wide",
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 32px;
        font-weight: 700;
        margin-bottom: 4px;
    }

    .subtitle {
        color: #666666;
        font-size: 15px;
        margin-bottom: 25px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def safe_float(value):
    """
    Safely convert a value to float.
    """

    try:
        return float(value or 0)

    except (TypeError, ValueError):
        return 0.0


def safe_list(value):
    """
    Convert values into a list.

    Supports:
    - Python lists
    - Pipe-separated strings
    - Normal strings
    - Empty values
    """

    if value is None:
        return []


    if isinstance(value, list):

        return [
            str(item).strip()
            for item in value
            if str(item).strip()
        ]


    if isinstance(value, str):

        value = value.strip()

        if not value:
            return []


        if "|" in value:

            return [
                item.strip()
                for item in value.split("|")
                if item.strip()
            ]


        return [value]


    return []


def get_score_category(score):
    """
    Convert overall score into a match category.
    """

    score = safe_float(score)


    if score >= 70:
        return "Strong Match"


    if score >= 40:
        return "Moderate Match"


    return "Low Match"


def load_results():
    """
    Load ranked candidates from JSON.
    """

    if not JSON_FILE.exists():
        return []


    try:

        with open(
            JSON_FILE,
            "r",
            encoding="utf-8",
        ) as file:

            data = json.load(file)


        if isinstance(data, list):
            return data


        return []


    except Exception as exc:

        st.error(
            f"Unable to read screening results: {exc}"
        )

        return []


def load_job_description():
    """
    Load the current Job Description.
    """

    if not JD_FILE.exists():
        return ""


    try:

        return JD_FILE.read_text(
            encoding="utf-8"
        )


    except Exception as exc:

        st.error(
            f"Unable to read Job Description: {exc}"
        )

        return ""


def create_dataframe(results):
    """
    Create ranking DataFrame.
    """

    rows = []


    for candidate in results:

        rows.append(
            {
                "Rank": candidate.get(
                    "rank",
                    "",
                ),

                "Candidate": candidate.get(
                    "candidate_name",
                    "Unknown",
                ),

                "Overall Score": safe_float(
                    candidate.get(
                        "overall_score",
                        0,
                    )
                ),

                "Skill Score": safe_float(
                    candidate.get(
                        "skill_score",
                        0,
                    )
                ),

                "Experience Score": safe_float(
                    candidate.get(
                        "experience_score",
                        0,
                    )
                ),

                "Education Score": safe_float(
                    candidate.get(
                        "education_score",
                        0,
                    )
                ),

                "Semantic Score": safe_float(
                    candidate.get(
                        "semantic_score",
                        0,
                    )
                ),

                "Match": get_score_category(
                    candidate.get("overall_score", 0)
                ),

                "Resume": candidate.get(
                    "resume_filename",
                    "",
                ),
            }
        )


    return pd.DataFrame(rows)


# ============================================================
# INITIALIZE DIRECTORIES
# ============================================================

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

JD_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


# ============================================================
# CLEAR OLD SCREENING SESSION ON APPLICATION START
# ============================================================
#
# IMPORTANT:
#
# This clears ONLY:
#
#   outputs/ranked_candidates.json
#   outputs/ranked_candidates.csv
#   data/uploads/
#
# It DOES NOT delete:
#
#   data/job_description/job_description.txt
#   data/resumes/
#
# Therefore your Job Description and original test resumes
# remain safe.
#
# ============================================================

if "app_initialized" not in st.session_state:

    # --------------------------------------------------------
    # Clear previous JSON results
    # --------------------------------------------------------

    if JSON_FILE.exists():

        try:

            JSON_FILE.unlink()

        except Exception:
            pass


    # --------------------------------------------------------
    # Clear previous CSV results
    # --------------------------------------------------------

    if CSV_FILE.exists():

        try:

            CSV_FILE.unlink()

        except Exception:
            pass


    # --------------------------------------------------------
    # Clear previous temporary uploads
    # --------------------------------------------------------

    if UPLOAD_DIR.exists():

        try:

            shutil.rmtree(
                UPLOAD_DIR
            )

        except Exception:
            pass


    # --------------------------------------------------------
    # DO NOT DELETE JD_FILE
    #
    # The existing:
    #
    # data/job_description/job_description.txt
    #
    # is intentionally preserved.
    # --------------------------------------------------------

    st.session_state.app_initialized = True


# ============================================================
# HEADER
# ============================================================

st.markdown(
    '<div class="main-title">'
    "AI Resume Screening Agent"
    "</div>",
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="subtitle">'
    "AI-powered candidate screening and ranking dashboard"
    "</div>",
    unsafe_allow_html=True,
)


# ============================================================
# UPLOAD & RUN SCREENING
# ============================================================

st.subheader(
    "Upload & Run Screening"
)

st.write(
    "Upload a Job Description and one or more resumes, "
    "then run the AI screening pipeline."
)


upload_col1, upload_col2 = st.columns(2)


# ============================================================
# JOB DESCRIPTION UPLOAD
# ============================================================

with upload_col1:

    st.markdown(
        "### Job Description"
    )


    uploaded_jd = st.file_uploader(
        "Upload Job Description",
        type=["txt"],
        key="job_description_upload",
    )


    # --------------------------------------------------------
    # Save uploaded JD immediately
    # --------------------------------------------------------

    if uploaded_jd is not None:

        try:

            JD_FILE.write_bytes(
                uploaded_jd.getvalue()
            )

            st.success(
                f"Uploaded: {uploaded_jd.name}"
            )

        except Exception as exc:

            st.error(
                f"Unable to save Job Description: {exc}"
            )


    else:

        # ----------------------------------------------------
        # Show existing JD if available
        # ----------------------------------------------------

        if JD_FILE.exists():

            st.info(
                "Existing Job Description is available."
            )

            st.caption(
                str(JD_FILE)
            )


# ============================================================
# RESUME UPLOAD
# ============================================================

with upload_col2:

    st.markdown(
        "### Resumes"
    )


    uploaded_resumes = st.file_uploader(
        "Upload Resumes",
        type=[
            "pdf",
            "docx",
            "txt",
        ],
        accept_multiple_files=True,
        key="resume_uploads",
    )


    if uploaded_resumes:

        st.success(
            f"{len(uploaded_resumes)} resume(s) uploaded."
        )


# ============================================================
# SHOW UPLOADED RESUMES
# ============================================================

if uploaded_resumes:

    with st.expander(
        "View Uploaded Resumes"
    ):

        for resume in uploaded_resumes:

            st.write(
                f"• {resume.name}"
            )


# ============================================================
# RUN SCREENING BUTTON
# ============================================================

if st.button(
    "Run AI Screening",
    type="primary",
    use_container_width=True,
):

    # --------------------------------------------------------
    # VALIDATE JOB DESCRIPTION
    # --------------------------------------------------------

    if uploaded_jd is None and not JD_FILE.exists():

        st.error(
            "Please upload a Job Description."
        )

        st.stop()


    # --------------------------------------------------------
    # VALIDATE RESUMES
    # --------------------------------------------------------

    if not uploaded_resumes:

        st.error(
            "Please upload at least one resume."
        )

        st.stop()


    # --------------------------------------------------------
    # BATCH REQUIREMENT
    # --------------------------------------------------------
    # The challenge requires the agent to handle 10+ resumes
    # in a single run. Do not cap the batch at 10.

    if len(uploaded_resumes) < 10:

        st.warning(
            f"You uploaded {len(uploaded_resumes)} resume(s). "
            "The challenge requires testing with 10+ resumes "
            "in a single run."
        )


    # --------------------------------------------------------
    # CREATE UPLOAD DIRECTORY
    # --------------------------------------------------------

    try:

        if UPLOAD_DIR.exists():

            shutil.rmtree(
                UPLOAD_DIR
            )


        UPLOAD_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )


    except Exception as exc:

        st.error(
            f"Unable to prepare upload directory: {exc}"
        )

        st.stop()


    # --------------------------------------------------------
    # SAVE RESUMES
    # --------------------------------------------------------

    saved_resume_count = 0


    try:

        for uploaded_resume in uploaded_resumes:

            # Prevent unsafe paths.
            safe_filename = Path(
                uploaded_resume.name
            ).name


            destination = (
                UPLOAD_DIR
                / safe_filename
            )


            destination.write_bytes(
                uploaded_resume.getvalue()
            )


            saved_resume_count += 1


    except Exception as exc:

        st.error(
            f"Unable to save resume: {exc}"
        )

        st.stop()


    # --------------------------------------------------------
    # RUN EXISTING AI PIPELINE
    # --------------------------------------------------------

    progress_message = st.empty()


    progress_message.info(
        "Reading Job Description..."
    )


    try:

        # ----------------------------------------------------
        # EXISTING PROJECT MODULES
        # ----------------------------------------------------

        from src.extraction.jd_extractor import (
            parse_job_description
        )

        from src.agent.batch_processor import (
            process_resumes
        )


        # ----------------------------------------------------
        # PARSE JOB DESCRIPTION
        # ----------------------------------------------------

        jd = parse_job_description(
            str(JD_FILE)
        )


        progress_message.info(
            f"Screening {saved_resume_count} resume(s)..."
        )


        # ----------------------------------------------------
        # PROCESS ONLY CURRENT UPLOADS
        # ----------------------------------------------------

        new_results = process_resumes(
            str(UPLOAD_DIR),
            jd,
        )


        # ----------------------------------------------------
        # CHECK RESULTS
        # ----------------------------------------------------

        if not new_results:

            progress_message.empty()

            st.error(
                "No screening results were generated."
            )

            st.stop()


        # ----------------------------------------------------
        # SAVE JSON
        # ----------------------------------------------------

        with open(
            JSON_FILE,
            "w",
            encoding="utf-8",
        ) as file:

            json.dump(
                new_results,
                file,
                indent=2,
                ensure_ascii=False,
            )


        # ----------------------------------------------------
        # SAVE CSV
        # ----------------------------------------------------

        from src.agent.output_writer import write_csv

        write_csv(
            new_results,
            str(CSV_FILE),
        )


        # ----------------------------------------------------
        # FINISHED
        # ----------------------------------------------------

        progress_message.empty()


        st.success(
            f"Screening completed successfully for "
            f"{saved_resume_count} resume(s)."
        )


        # Refresh dashboard.
        st.rerun()


    except Exception as exc:

        progress_message.empty()


        st.error(
            "Screening failed."
        )


        st.exception(
            exc
        )


# ============================================================
# LOAD CURRENT RESULTS
# ============================================================

results = load_results()


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.header(
        "Dashboard Controls"
    )


    if st.button(
        "Refresh Results",
        use_container_width=True,
    ):

        st.rerun()


    st.divider()


    st.subheader(
        "Filters"
    )


    minimum_score = st.slider(
        "Minimum Overall Score",
        min_value=0,
        max_value=100,
        value=0,
        step=5,
    )


    match_filter = st.selectbox(
        "Match Category",
        [
            "All",
            "Strong Match",
            "Moderate Match",
            "Low Match",
        ],
    )


# ============================================================
# NO RESULTS
# ============================================================

if not results:

    st.divider()


    st.info(
        "No screening results available yet."
    )


    st.write(
        "Upload a Job Description and resumes above, "
        "then click **Run AI Screening**."
    )


    st.stop()


# ============================================================
# FILTER RESULTS
# ============================================================

filtered_results = []


for candidate in results:

    score = safe_float(
        candidate.get(
            "overall_score",
            0,
        )
    )


    category = get_score_category(
        score
    )


    if score < minimum_score:
        continue


    if (
        match_filter != "All"
        and category != match_filter
    ):
        continue


    filtered_results.append(
        candidate
    )


# ============================================================
# SCREENING SUMMARY
# ============================================================

scores = [
    safe_float(
        candidate.get(
            "overall_score",
            0,
        )
    )

    for candidate in results
]


if scores:

    average_score = (
        sum(scores)
        / len(scores)
    )

else:

    average_score = 0.0


strong_matches = sum(
    1
    for score in scores
    if score >= 70
)


moderate_matches = sum(
    1
    for score in scores
    if 40 <= score < 70
)


low_matches = sum(
    1
    for score in scores
    if score < 40
)


top_candidate = (
    results[0].get(
        "candidate_name",
        "Unknown",
    )
    if results
    else "None"
)


# ============================================================
# SCREENING OVERVIEW
# ============================================================

st.subheader(
    "Screening Overview"
)


col1, col2, col3, col4, col5 = st.columns(5)


with col1:

    st.metric(
        "Candidates",
        len(results),
    )


with col2:

    st.metric(
        "Strong Matches",
        strong_matches,
    )


with col3:

    st.metric(
        "Moderate Matches",
        moderate_matches,
    )


with col4:

    st.metric(
        "Average Score",
        f"{average_score:.2f}",
    )


with col5:

    st.metric(
        "Top Candidate",
        top_candidate,
    )


st.divider()


# ============================================================
# JOB DESCRIPTION
# ============================================================

st.subheader(
    "Job Description"
)


jd_text = load_job_description()


if jd_text:

    with st.expander(
        "View Job Description",
        expanded=False,
    ):

        st.text(
            jd_text
        )

else:

    st.warning(
        "No Job Description available."
    )


st.divider()


# ============================================================
# RANKED CANDIDATES
# ============================================================

st.subheader(
    f"Ranked Candidates ({len(filtered_results)})"
)


if not filtered_results:

    st.warning(
        "No candidates match the selected filters."
    )

else:

    dataframe = create_dataframe(
        filtered_results
    )


    st.dataframe(
        dataframe,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Overall Score": st.column_config.NumberColumn(
                "Overall Score", format="%.2f"
            ),
            "Skill Score": st.column_config.NumberColumn(
                "Skill Score", format="%.2f"
            ),
            "Experience Score": st.column_config.NumberColumn(
                "Experience Score", format="%.2f"
            ),
            "Education Score": st.column_config.NumberColumn(
                "Education Score", format="%.2f"
            ),
            "Semantic Score": st.column_config.NumberColumn(
                "Semantic Score", format="%.2f"
            ),
        },
    )


st.divider()


# ============================================================
# CANDIDATE DETAILS
# ============================================================

st.subheader(
    "Candidate Details"
)


if not filtered_results:

    st.info(
        "No candidate is available."
    )

else:

    candidate_options = []


    for candidate in filtered_results:

        rank = candidate.get(
            "rank",
            "",
        )


        name = candidate.get(
            "candidate_name",
            "Unknown",
        )


        candidate_options.append(
            f"{rank}. {name}"
        )


    selected_candidate = st.selectbox(
        "Select a candidate",
        candidate_options,
    )


    selected_index = (
        candidate_options.index(
            selected_candidate
        )
    )


    candidate = (
        filtered_results[
            selected_index
        ]
    )


    # ========================================================
    # CANDIDATE HEADER
    # ========================================================

    name = candidate.get(
        "candidate_name",
        "Unknown Candidate",
    )


    resume_filename = candidate.get(
        "resume_filename",
        "",
    )


    overall_score = safe_float(
        candidate.get(
            "overall_score",
            0,
        )
    )


    category = get_score_category(
        overall_score
    )


    st.markdown(
        f"### {name}"
    )


    if resume_filename:

        st.caption(
            f"Resume: {resume_filename}"
        )


    # ========================================================
    # OVERALL SCORE
    # ========================================================

    score_col1, score_col2 = st.columns(
        [1, 3]
    )


    with score_col1:

        st.metric(
            "Overall Score",
            f"{overall_score:.2f}/100",
        )


        if category == "Strong Match":

            st.success(
                "Strong Match"
            )


        elif category == "Moderate Match":

            st.warning(
                "Moderate Match"
            )


        else:

            st.error(
                "Low Match"
            )


    with score_col2:

        st.write(
            "Overall Candidate Score"
        )


        st.progress(
            min(
                max(
                    overall_score / 100,
                    0,
                ),
                1,
            )
        )


    # ========================================================
    # SCORE BREAKDOWN
    # ========================================================

    st.markdown(
        "#### Score Breakdown"
    )


    score_col1, score_col2, score_col3, score_col4 = (
        st.columns(4)
    )


    with score_col1:

        st.metric(
            "Skills",
            f"{safe_float(candidate.get('skill_score', 0)):.2f}",
        )


    with score_col2:

        st.metric(
            "Experience",
            f"{safe_float(candidate.get('experience_score', 0)):.2f}",
        )


    with score_col3:

        st.metric(
            "Education",
            f"{safe_float(candidate.get('education_score', 0)):.2f}",
        )


    with score_col4:

        st.metric(
            "Semantic",
            f"{safe_float(candidate.get('semantic_score', 0)):.2f}",
        )


    st.divider()


    # ========================================================
    # MATCHED / MISSING SKILLS
    # ========================================================

    left_column, right_column = st.columns(2)


    with left_column:

        st.markdown(
            "#### Matched Skills"
        )


        matched_skills = safe_list(
            candidate.get(
                "matched_skills",
                [],
            )
        )


        if matched_skills:

            for skill in matched_skills:

                st.success(
                    f"✓ {skill}"
                )

        else:

            st.info(
                "No matched skills identified."
            )


    with right_column:

        st.markdown(
            "#### Missing Skills"
        )


        missing_skills = safe_list(
            candidate.get(
                "missing_skills",
                [],
            )
        )


        if missing_skills:

            for skill in missing_skills:

                st.error(
                    f"✗ {skill}"
                )

        else:

            st.success(
                "No missing required skills."
            )


    st.divider()


    # ========================================================
    # STRENGTHS / GAPS
    # ========================================================

    left_column, right_column = st.columns(2)


    with left_column:

        st.markdown(
            "#### Strengths"
        )


        strengths = safe_list(
            candidate.get(
                "strengths",
                [],
            )
        )


        if strengths:

            for strength in strengths:

                st.write(
                    f"• {strength}"
                )

        else:

            st.info(
                "No strengths identified."
            )


    with right_column:

        st.markdown(
            "#### Gaps"
        )


        gaps = safe_list(
            candidate.get(
                "gaps",
                [],
            )
        )


        if gaps:

            for gap in gaps:

                st.write(
                    f"• {gap}"
                )

        else:

            st.info(
                "No major gaps identified."
            )


    st.divider()


    # ========================================================
    # AI ASSESSMENT
    # ========================================================

    st.markdown(
        "#### AI Assessment"
    )


    assessment = candidate.get(
        "assessment",
        "",
    )


    if assessment:

        st.info(
            assessment
        )

    else:

        st.info(
            "No assessment available."
        )


    # ========================================================
    # DETAILED AI REASONING
    # ========================================================

    with st.expander(
        "View Detailed AI Reasoning",
        expanded=False,
    ):

        reasoning = candidate.get(
            "reasoning",
            "",
        )


        if reasoning:

            st.write(
                reasoning
            )

        else:

            st.info(
                "No detailed reasoning available."
            )


    # ========================================================
    # CANDIDATE DATA
    # ========================================================

    with st.expander(
        "View Candidate Data",
        expanded=False,
    ):

        st.json(
            candidate
        )


# ============================================================
# EXPORT RESULTS
# ============================================================

st.divider()


st.subheader(
    "Export Results"
)


download_col1, download_col2 = st.columns(2)


with download_col1:

    if CSV_FILE.exists():

        csv_data = CSV_FILE.read_bytes()


        st.download_button(
            label="Download CSV",
            data=csv_data,
            file_name="ranked_candidates.csv",
            mime="text/csv",
            use_container_width=True,
        )

    else:

        st.info(
            "CSV will be available after screening."
        )


with download_col2:

    if JSON_FILE.exists():

        json_data = JSON_FILE.read_bytes()


        st.download_button(
            label="Download JSON",
            data=json_data,
            file_name="ranked_candidates.json",
            mime="application/json",
            use_container_width=True,
        )

    else:

        st.info(
            "JSON will be available after screening."
        )


# ============================================================
# SCORING / MODEL / LIMITATIONS
# ============================================================

with st.expander("Scoring Method & NLP Approach", expanded=False):

    st.markdown("### Final score")
    st.code(
        "Overall = (Skills × 0.40) + (Experience × 0.30) "
        "+ (Semantic × 0.20) + (Education × 0.10)"
    )
    st.write(
        "Skills contribute 40%, experience 30%, semantic relevance "
        "20%, and education 10%. Each component is normalized to "
        "0–100 before the weighted sum."
    )

    st.markdown("### NLP semantic similarity")
    st.write(
        "The agent uses the Sentence Transformers model "
        "`all-MiniLM-L6-v2`. It embeds the complete resume and job "
        "description, then computes cosine similarity. The similarity "
        "is converted to a 0–100 semantic score."
    )
    st.code(
        "resume embedding ↔ JD embedding → cosine similarity → × 100"
    )

    st.markdown("### Match thresholds")
    st.write(
        "Strong Match: ≥ 70 | Moderate Match: 40–69.99 | "
        "Low Match: < 40"
    )

with st.expander("Design Decisions & Trade-offs", expanded=False):
    st.markdown(
        "- **Structured matching + semantic similarity:** exact skill, "
        "experience, and education checks are interpretable, while "
        "semantic similarity captures broader relevance.\n"
        "- **Lightweight embedding model:** `all-MiniLM-L6-v2` keeps the "
        "agent fast and practical for a 24-hour challenge rather than "
        "requiring a large generative model for every candidate.\n"
        "- **Deterministic scoring:** fixed weights make rankings "
        "reproducible and explainable."
    )

with st.expander("Limitations", expanded=False):
    st.markdown(
        "- Resume extraction quality depends on the source document's "
        "text layer and formatting.\n"
        "- Skill extraction currently relies on a maintained technical "
        "skill/alias vocabulary.\n"
        "- Experience extraction is heuristic and may miss unusual date "
        "formats or implicit experience.\n"
        "- Semantic similarity measures textual relevance; it does not "
        "prove technical proficiency.\n"
        "- The agent is a screening aid and should not be the sole basis "
        "for a hiring decision."
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()


st.caption(
    "AI Resume Screening Agent | "
    "Resume extraction | "
    "Skill matching | "
    "Experience matching | "
    "Education matching | "
    "Semantic similarity | "
    "Candidate ranking"
)