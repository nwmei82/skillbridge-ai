
"""
Skill Taxonomy Service

Responsibilities:
1. Normalize skill names into canonical names.
2. Map skill names to their categories.
3. Support aliases and different naming conventions.
"""

import re


SKILL_TAXONOMY = {
    "python": {
        "canonical_name": "Python",
        "category": "Programming Language",
        "aliases": ["python", "py"],
    },
    "typescript": {
        "canonical_name": "TypeScript",
        "category": "Programming Language",
        "aliases": ["typescript", "ts"],
    },
    "javascript": {
        "canonical_name": "JavaScript",
        "category": "Programming Language",
        "aliases": ["javascript", "js", "ecmascript"],
    },
    "node.js": {
        "canonical_name": "Node.js",
        "category": "Backend Technology",
        "aliases": ["node.js", "nodejs", "node"],
    },
    "express.js": {
        "canonical_name": "Express.js",
        "category": "Backend Framework",
        "aliases": ["express", "express.js", "expressjs"],
    },
    "fastapi": {
        "canonical_name": "FastAPI",
        "category": "Backend Framework",
        "aliases": ["fastapi", "fast api"],
    },
    "postgresql": {
        "canonical_name": "PostgreSQL",
        "category": "Database",
        "aliases": ["postgresql", "postgres", "postgre"],
    },
    "mysql": {
        "canonical_name": "MySQL",
        "category": "Database",
        "aliases": ["mysql"],
    },
    "rest api": {
        "canonical_name": "REST API",
        "category": "API",
        "aliases": ["rest api", "restful api", "restful services"],
    },
    "docker": {
        "canonical_name": "Docker",
        "category": "DevOps",
        "aliases": ["docker", "docker container"],
    },
    "git": {
        "canonical_name": "Git",
        "category": "Version Control",
        "aliases": ["git", "version control"],
    },
    "redis": {
        "canonical_name": "Redis",
        "category": "Database",
        "aliases": ["redis"],
    },
    "ci/cd": {
        "canonical_name": "CI/CD",
        "category": "DevOps",
        "aliases": [
            "ci/cd",
            "cicd",
            "continuous integration",
            "continuous deployment",
            "continuous delivery",
        ],
    },
}


def _clean_skill_name(skill_name: str) -> str:
    """
    Clean a skill name before normalization.

    Example:
        "  PYTHON  " -> "python"
        "Node.JS" -> "node.js"
    """
    if not skill_name or not skill_name.strip():
        return ""

    cleaned_name = skill_name.strip().lower()
    cleaned_name = re.sub(r"\s+", " ", cleaned_name)

    return cleaned_name


def normalize_skill(skill_name: str) -> str:
    """
    Convert a skill name or alias into its canonical name.

    Example:
        normalize_skill("py") -> "Python"
        normalize_skill("postgres") -> "PostgreSQL"
        normalize_skill("JS") -> "JavaScript"

    Unknown skills are returned in lowercase.
    """
    cleaned_name = _clean_skill_name(skill_name)

    if not cleaned_name:
        return ""

    for skill_data in SKILL_TAXONOMY.values():
        aliases = skill_data["aliases"]

        if cleaned_name in aliases:
            return skill_data["canonical_name"]

    # Keep unknown skills instead of discarding them.
    return cleaned_name


def get_skill_category(skill_name: str) -> str | None:
    """
    Return the category of a skill.

    Example:
        get_skill_category("Python") -> "Programming Language"
        get_skill_category("PostgreSQL") -> "Database"

    Return None when the skill is not in the taxonomy.
    """
    cleaned_name = _clean_skill_name(skill_name)

    if not cleaned_name:
        return None

    for skill_data in SKILL_TAXONOMY.values():
        aliases = skill_data["aliases"]
        canonical_name = skill_data["canonical_name"].lower()

        if cleaned_name in aliases or cleaned_name == canonical_name:
            return skill_data["category"]

    return None
