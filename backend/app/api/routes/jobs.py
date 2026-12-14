
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import logging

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
    try:
        # 1. Parse Job Description with Gemini
        parsed_job = parse_job_description(
            job_data.description
        )

        # 2. Create Job record
        job = Job(
            user_id=current_user.id,
            job_title=job_data.job_title,
            company_name=job_data.company_name,
            description=job_data.description,
        )

        db.add(job)

        # Get job.id before inserting job skills
        db.flush()

        # 3. Prepare required skills
        all_skills = []

        for skill in parsed_job.required_skills:
            all_skills.append((skill, "required"))

        # 4. Prepare preferred skills
        for skill in parsed_job.preferred_skills:
            all_skills.append((skill, "preferred"))

        # 5. Normalize and save skills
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

        # 6. Commit Job and Skills together
        db.commit()
        db.refresh(job)

        return job

    except Exception as error:
        db.rollback()

        logger.exception("Failed to create job")

        raise HTTPException(
            status_code=502,
            detail="Failed to create and parse job.",
        ) from error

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
            status_code=404,
            detail="Job not found.",
        )

    return job