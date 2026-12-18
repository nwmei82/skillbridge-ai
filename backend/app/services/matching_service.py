
from sqlalchemy.orm import Session

from app.models.resume import Resume
from app.models.job import Job

from app.services.matching_engine import match_skills
from app.services.skill_gap_service import analyze_skill_gaps
from app.services.learning_roadmap_service import (
    generate_learning_roadmap,
)


def analyze_resume_job_match(
    db: Session,
    resume_id: int,
    job_id: int,
    user_id: int,
) -> dict:
    # 1. Find resume belonging to the current user.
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

    # 2. Find job belonging to the current user.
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

    # 3. Get skills from database.
    resume_skills = resume.skills
    job_skills = job.skills

    # 4. Match resume skills with job skills.
    matching_result = match_skills(
        db=db,
        resume_skills=resume_skills,
        job_skills=job_skills,
    )

    # 5. Analyze missing skills and priorities.
    skill_gap_result = analyze_skill_gaps(
        matching_result=matching_result
    )

    # 6. Generate learning roadmap.
    learning_roadmap = generate_learning_roadmap(
        skill_gap_analysis=skill_gap_result
    )

    # 7. Return all analysis results.
    return {
        "resume_id": resume.id,
        "job_id": job.id,
        "job_title": job.job_title,
        **matching_result,
        "skill_gap_analysis": skill_gap_result,
        "learning_roadmap": learning_roadmap,
    }
