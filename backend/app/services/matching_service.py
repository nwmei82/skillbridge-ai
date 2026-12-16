
from sqlalchemy.orm import Session

from app.models.resume import Resume
from app.models.job import Job

from app.services.matching_engine import match_skills
from app.services.skill_gap_service import analyze_skill_gaps


def analyze_resume_job_match(
    db: Session,
    resume_id: int,
    job_id: int,
    user_id: int,
) -> dict:
    """
    Analyze Resume Skills against Job Requirements.

    1. Fetch Resume and Job from PostgreSQL
    2. Validate ownership
    3. Fetch Skills
    4. Call Matching Engine
    5. Analyze Skill Gaps
    6. Return combined result
    """

    # 1. Fetch Resume and validate ownership
    resume = (
        db.query(Resume)
        .filter(
            Resume.id == resume_id,
            Resume.user_id == user_id,
        )
        .first()
    )

    if resume is None:
        raise ValueError("Resume not found.")

    # 2. Fetch Job and validate ownership
    job = (
        db.query(Job)
        .filter(
            Job.id == job_id,
            Job.user_id == user_id,
        )
        .first()
    )

    if job is None:
        raise ValueError("Job not found.")

    # 3. Get skills
    resume_skills = resume.skills
    job_skills = job.skills

    # 4. Run Matching Engine
    matching_result = match_skills(
        db=db,
        resume_skills=resume_skills,
        job_skills=job_skills,
    )

    # 5. Run Skill Gap Analysis
    skill_gap_result = analyze_skill_gaps(
        matching_result=matching_result
    )

    # 6. Combine results
    return {
        "resume_id": resume.id,
        "job_id": job.id,
        "job_title": job.job_title,
        **matching_result,
        "skill_gap_analysis": skill_gap_result,
    }
