
"""
Learning Roadmap Service

Convert Skill Gap Analysis into an ordered learning roadmap.

This service uses rule-based logic.
It does not call Gemini or any external AI API.
"""


# Learning topics for each skill.
SKILL_LEARNING_PATHS = {
    "rest api": {
        "learning_objective": (
            "Understand how to design and develop RESTful APIs."
        ),
        "topics": [
            "HTTP Methods and Status Codes",
            "REST API Principles",
            "Request and Response Design",
            "API Validation and Error Handling",
            "API Authentication",
        ],
        "practice_task": (
            "Build a CRUD REST API with proper HTTP methods, "
            "validation, and error handling."
        ),
    },

    "docker": {
        "learning_objective": (
            "Understand containerization and how to run backend applications."
        ),
        "topics": [
            "Containerization Fundamentals",
            "Docker Images and Containers",
            "Dockerfile",
            "Docker Compose",
            "Container Networking and Volumes",
        ],
        "practice_task": (
            "Containerize a backend application and its database "
            "using Docker Compose."
        ),
    },

    "fastapi": {
        "learning_objective": (
            "Learn how to build backend APIs using FastAPI."
        ),
        "topics": [
            "FastAPI Project Structure",
            "Path and Query Parameters",
            "Pydantic Request and Response Schemas",
            "Dependency Injection",
            "Database Integration with SQLAlchemy",
            "Authentication and Authorization",
        ],
        "practice_task": (
            "Build a CRUD API using FastAPI, PostgreSQL, "
            "and SQLAlchemy."
        ),
    },

    "redis": {
        "learning_objective": (
            "Understand in-memory data storage and caching."
        ),
        "topics": [
            "Redis Fundamentals",
            "Key-Value Data Structures",
            "Redis Commands",
            "Caching Strategies",
            "Cache Expiration and Invalidation",
        ],
        "practice_task": (
            "Add Redis caching to an API endpoint "
            "and test cache expiration."
        ),
    },

    "ci/cd": {
        "learning_objective": (
            "Understand how to automate testing and deployment."
        ),
        "topics": [
            "CI/CD Fundamentals",
            "Git Branching and Pull Requests",
            "Automated Testing",
            "GitHub Actions",
            "Build and Deployment Pipelines",
        ],
        "practice_task": (
            "Create a GitHub Actions workflow that runs "
            "automated tests when code is pushed."
        ),
    },
}


DEFAULT_LEARNING_PATH = {
    "learning_objective": (
        "Understand the fundamentals of this skill "
        "and learn how it is used in software development."
    ),
    "topics": [
        "Fundamental Concepts",
        "Core Features",
        "Common Use Cases",
        "Practical Implementation",
    ],
    "practice_task": (
        "Build a small practical project using this skill."
    ),
}


def _normalize_skill_name(skill_name: str | None) -> str:
    """
    Normalize skill names for learning path lookup.
    """
    if not skill_name:
        return ""

    return " ".join(skill_name.strip().casefold().split())


def _get_learning_path(skill_name: str | None) -> dict:
    """
    Get predefined learning topics for a skill.
    """
    normalized_name = _normalize_skill_name(skill_name)

    return SKILL_LEARNING_PATHS.get(
        normalized_name,
        DEFAULT_LEARNING_PATH,
    )


def _get_related_context(
    skill_name: str,
    related_skill_insights: list,
) -> list:
    """
    Find existing related skills that can help the user
    learn the target skill.
    """
    normalized_target = _normalize_skill_name(skill_name)

    related_context = []

    for insight in related_skill_insights:
        target_skill = _normalize_skill_name(
            insight.get("target_skill")
        )

        if target_skill != normalized_target:
            continue

        related_context.append({
            "existing_skill": insight.get("existing_skill"),
            "relationship": insight.get("relationship"),
            "description": insight.get("description"),
            "learning_note": (
                f"Use your experience with "
                f"{insight.get('existing_skill')} "
                f"as a starting point when learning {skill_name}."
            ),
        })

    return related_context


def generate_learning_roadmap(
    skill_gap_analysis: dict,
) -> dict:
    """
    Generate an ordered learning roadmap from Skill Gap Analysis.

    Required skills are placed before preferred skills.
    Related skills are included as supporting learning context.
    """

    required_gaps = skill_gap_analysis.get(
        "required_gaps", []
    )

    preferred_gaps = skill_gap_analysis.get(
        "preferred_gaps", []
    )

    related_skill_insights = skill_gap_analysis.get(
        "related_skill_insights", []
    )

    # Sort each group by importance.
    required_gaps = sorted(
        required_gaps,
        key=lambda item: item.get("importance", 0),
        reverse=True,
    )

    preferred_gaps = sorted(
        preferred_gaps,
        key=lambda item: item.get("importance", 0),
        reverse=True,
    )

    # Required skills always come before preferred skills.
    ordered_gaps = required_gaps + preferred_gaps

    learning_steps = []

    for index, gap in enumerate(ordered_gaps, start=1):
        skill_name = gap.get("skill_name", "Unknown Skill")

        learning_path = _get_learning_path(skill_name)

        related_context = _get_related_context(
            skill_name=skill_name,
            related_skill_insights=related_skill_insights,
        )

        learning_steps.append({
            "step": index,
            "skill_name": skill_name,
            "skill_type": gap.get("skill_type"),
            "priority": gap.get("priority"),
            "importance": gap.get("importance", 1),
            "category": gap.get("category"),
            "learning_objective": (
                learning_path["learning_objective"]
            ),
            "topics": learning_path["topics"],
            "practice_task": learning_path["practice_task"],
            "related_skills": related_context,
        })

    return {
        "total_learning_steps": len(learning_steps),
        "required_step_count": len(required_gaps),
        "preferred_step_count": len(preferred_gaps),
        "learning_steps": learning_steps,
    }
