
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class JobCreate(BaseModel):
    job_title: str = Field(min_length=1, max_length=255)
    company_name: str | None = Field(default=None, max_length=255)
    description: str = Field(min_length=10)


class JobSkill(BaseModel):
    skill_name: str
    skill_category: str | None = None
    importance: str = "required"


class JobRequirement(BaseModel):
    job_title: str
    required_skills: list[JobSkill] = Field(default_factory=list)
    preferred_skills: list[JobSkill] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    experience_years: int | None = None
    education: str | None = None


class JobParseRequest(BaseModel):
    job_description: str = Field(
        min_length=50,
        max_length=20000,
    )


class JobResponse(BaseModel):
    id: int
    user_id: int
    job_title: str
    company_name: str | None
    description: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
