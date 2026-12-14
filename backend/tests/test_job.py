
from app.schemas.job import JobRequirement, JobSkill


job = JobRequirement(
    job_title="Junior Backend Developer",
    required_skills=[
        JobSkill(skill_name="Python", skill_category="Programming Language"),
        JobSkill(skill_name="PostgreSQL", skill_category="Database"),
        JobSkill(skill_name="REST API", skill_category="Backend"),
    ],
    preferred_skills=[
        JobSkill(
            skill_name="FastAPI",
            skill_category="Backend",
            importance="preferred",
        )
    ],
    responsibilities=[
        "Develop backend APIs",
        "Design databases",
    ],
    experience_years=0,
    education="Bachelor's Degree",
)

print(job.model_dump_json(indent=2))
