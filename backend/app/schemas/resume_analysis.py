
from pydantic import BaseModel, Field


class ExtractedSkill(BaseModel):
    skill_name: str = Field(
        description="Original skill name found in the resume"
    )

    normalized_name: str = Field(
        description="Normalized skill name in lowercase"
    )

    category: str | None = Field(
        default=None,
        description="Skill category, such as Programming Language or Database"
    )

    proficiency: str | None = Field(
        default=None,
        description="Skill proficiency only when supported by resume evidence"
    )


class ResumeAnalysis(BaseModel):
    full_name: str | None = Field(
        default=None,
        description="Candidate's full name"
    )

    skills: list[ExtractedSkill] = Field(
        default_factory=list,
        description="Skills extracted from the resume"
    )

    experience_summary: str | None = Field(
        default=None,
        description="Summary of work experience"
    )

    education_summary: str | None = Field(
        default=None,
        description="Summary of education"
    )
