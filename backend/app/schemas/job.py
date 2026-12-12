from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class JobCreate(BaseModel):
    job_title: str = Field(min_length=1, max_length=255)
    company_name: str | None = Field(default=None, max_length=255)
    description: str = Field(min_length=10)


class JobResponse(BaseModel):
    id: int
    job_title: str
    company_name: str | None
    description: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)