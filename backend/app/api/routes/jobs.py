
import logging

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.api.deps import get_current_user
from app.models.job import Job, JobSkill as JobSkillModel
from app.models.user import User
from app.schemas.job import JobCreate, JobResponse
from app.services.job_parser import parse_job_description
from app.services.skill_taxonomy import (
    normalize_skill,
    get_skill_category,
)


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/jobs",
    tags=["Jobs"],
)


@router.post(
    "",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_job(
    job_data: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 1. Create and save Job first
    job = Job(
        user_id=current_user.id,
        job_title=job_data.job_title,
        company_name=job_data.company_name,
        description=job_data.description,
    )

    try:
        db.add(job)
        db.commit()
        db.refresh(job)

    except Exception as error:
        db.rollback()
        logger.exception("Failed to save job")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save job.",
        ) from error

    # 2. Analyze Job Description with Gemini
    try:
        parsed_job = parse_job_description(
            job_data.description
        )

    except Exception:
        logger.exception(
            "Job was saved, but Gemini failed to parse job description. "
            "Job ID: %s",
            job.id,
        )

        # Keep the saved Job even if Gemini is unavailable
        return job

    # 3. Prepare required and preferred skills
    all_skills = []

    for skill in parsed_job.required_skills:
        all_skills.append((skill, "required"))

    for skill in parsed_job.preferred_skills:
        all_skills.append((skill, "preferred"))

    # 4. Normalize and save extracted skills
    try:
        for skill, skill_type in all_skills:
            normalized_name = normalize_skill(
                skill.skill_name
            )

            category = (
                get_skill_category(normalized_name)
                or skill.skill_category
            )

            importance = (
                2 if skill_type == "required" else 1
            )

            job_skill = JobSkillModel(
                job_id=job.id,
                skill_name=skill.skill_name,
                normalized_name=normalized_name,
                skill_category=category,
                skill_type=skill_type,
                importance=importance,
            )

            db.add(job_skill)

        # 5. Commit extracted skills
        db.commit()
        db.refresh(job)

        logger.info(
            "Job created and analyzed successfully. Job ID: %s",
            job.id,
        )

    except Exception as error:
        db.rollback()

        logger.exception(
            "Job was saved, but failed to save extracted skills. "
            "Job ID: %s",
            job.id,
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Job was saved, but failed to save extracted skills.",
        ) from error

    return job


@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    job = (
        db.query(Job)
        .filter(
            Job.id == job_id,
            Job.user_id == current_user.id,
        )
        .first()
    )

    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found.",
        )

    return job


@router.get(
    "",
    response_model=list[JobResponse],
)
def get_jobs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Job)
        .filter(Job.user_id == current_user.id)
        .order_by(
            Job.created_at.desc(),
            Job.id.desc(),
        )
        .all()
    )
