
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.api.deps import get_current_user
from app.models.resume import Resume
from app.models.job import Job
from app.services.matching_service import analyze_resume_job_match


router = APIRouter(
    prefix="/matching",
    tags=["Matching"],
)


@router.get("/latest")
def analyze_latest_matching(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Analyze the latest Resume against the latest Job
    belonging to the authenticated user.
    """

    # 1. Get the latest Resume
    latest_resume = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(
            Resume.created_at.desc(),
            Resume.id.desc(),
        )
        .first()
    )

    if latest_resume is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No resume found. Please upload a resume first.",
        )

    # 2. Get the latest Job
    latest_job = (
        db.query(Job)
        .filter(Job.user_id == current_user.id)
        .order_by(
            Job.created_at.desc(),
            Job.id.desc(),
        )
        .first()
    )

    if latest_job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No job found. Please create a job first.",
        )

    # 3. Analyze using the existing matching service
    try:
        result = analyze_resume_job_match(
            db=db,
            resume_id=latest_resume.id,
            job_id=latest_job.id,
            user_id=current_user.id,
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error


@router.get("/{resume_id}/{job_id}")
def analyze_matching(
    resume_id: int,
    job_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Analyze Resume Skills against Job Requirements.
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
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error
