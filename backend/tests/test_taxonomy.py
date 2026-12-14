
from app.services.skill_taxonomy import (
    normalize_skill,
    get_skill_category,
)

skills = [
    "PYTHON",
    "py",
    "NodeJS",
    "postgres",
    "JavaScript",
    "Fast API",
    "Docker",
    "React",
]

for skill in skills:
    normalized = normalize_skill(skill)
    category = get_skill_category(normalized)

    print(
        f"Original: {skill:15} "
        f"Normalized: {normalized:15} "
        f"Category: {category}"
    )
