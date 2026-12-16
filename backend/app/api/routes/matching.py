
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.api.deps import get_current_user
from app.services.matching_service import analyze_resume_job_match


router = APIRouter(
    prefix="/matching",
    tags=["Matching"],
)


@router.get("/{resume_id}/{job_id}")
def analyze_matching(
    resume_id: int,
    job_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Analyze Resume Skills against Job Requirements.

    Authentication:
    - Bearer JWT Token

    Parameters:
    - resume_id: Resume ID
    - job_id: Job ID

    User ID is extracted from the authenticated user.
    """

    try:
        result = analyze_resume_job_match(
            db=db,
            resume_id=resume_id,
            job_id=job_id,
            user_id=current_user.id,
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error
