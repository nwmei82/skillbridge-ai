
from app.services.gemini import analyze_resume


sample_resume = """
MEI SAMPLE

Backend Developer

Technical Skills:
Python, FastAPI, PostgreSQL, Node.js, TypeScript

Experience:
Backend Developer Intern

- Developed REST APIs using Node.js and Express.
- Worked with PostgreSQL databases.
- Built backend applications using TypeScript.

Education:
Bachelor of Science in Computer Science
"""

result = analyze_resume(sample_resume)

print("\n========== RESUME ANALYSIS ==========")

print(result.model_dump_json(indent=2))

print("\n========== EXTRACTED SKILLS ==========")

for skill in result.skills:
    print(
        f"{skill.skill_name} | "
        f"{skill.normalized_name} | "
        f"{skill.category} | "
        f"{skill.proficiency}"
    )
