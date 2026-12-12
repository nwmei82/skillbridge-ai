
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.resume_analysis import ResumeAnalysis


class ResumeResponse(BaseModel):
    id: int
    file_name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ResumeUploadResponse(BaseModel):
    id: int
    file_name: str
    created_at: datetime
    analysis: ResumeAnalysis
