from typing import List, Optional

from pydantic import BaseModel, Field


class Education(BaseModel):
    degree: str
    field: Optional[str] = None
    institution: Optional[str] = None
    graduation_year: Optional[int] = None


class WorkExperience(BaseModel):
    job_title: Optional[str] = None
    company: Optional[str] = None
    years: float = 0.0
    description: Optional[str] = None


class CandidateProfile(BaseModel):
    candidate_id: str
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

    skills: List[str] = Field(default_factory=list)

    experience_years: float = 0.0
    work_experience: List[WorkExperience] = Field(default_factory=list)

    education: List[Education] = Field(default_factory=list)

    raw_text: str = ""


class JobDescription(BaseModel):
    job_title: Optional[str] = None

    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)

    minimum_experience_years: float = 0.0

    education_requirements: List[str] = Field(default_factory=list)

    raw_text: str = ""


class ScreeningResult(BaseModel):
    candidate_id: str
    candidate_name: Optional[str] = None

    overall_score: float = 0.0

    skills_score: float = 0.0
    experience_score: float = 0.0
    education_score: float = 0.0
    semantic_similarity: float = 0.0

    matched_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)

    reasoning: Optional[str] = None

    rank: Optional[int] = None