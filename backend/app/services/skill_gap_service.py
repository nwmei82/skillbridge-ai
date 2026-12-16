
from collections import Counter


PRIORITY_LEVELS = {
    "required": "high",
    "preferred": "medium",
}

SKILL_CATEGORY_GUIDANCE = {
    "programming language": (
        "Practice programming fundamentals and build "
        "small projects using this language."
    ),
    "backend technology": (
        "Practice building backend applications and APIs."
    ),
    "backend framework": (
        "Build a small backend project using this framework."
    ),
    "database": (
        "Practice database design, queries, and data management."
    ),
    "api": (
        "Practice designing and developing RESTful APIs."
    ),
    "devops": (
        "Practice development workflows, deployment, "
        "and infrastructure fundamentals."
    ),
    "version control": (
        "Practice version control workflows using Git."
    ),
}


def _get_priority(skill: dict) -> str:
    """
    Determine skill gap priority from job requirement type.
    """
    skill_type = (
        skill.get("skill_type") or "preferred"
    ).strip().lower()

    return PRIORITY_LEVELS.get(skill_type, "medium")


def _get_learning_guidance(category: str | None) -> str:
    """
    Return learning guidance based on skill category.
    """
    if not category:
        return "Learn the fundamentals and practice with a small project."

    normalized_category = category.strip().lower()

    return SKILL_CATEGORY_GUIDANCE.get(
        normalized_category,
        "Study the fundamentals and practice with a practical project."
    )


def analyze_skill_gaps(matching_result: dict) -> dict:
    """
    Analyze missing skills and related skills from matching results.

    This service does not call Gemini.
    It uses deterministic rule-based logic.
    """

    missing_skills = matching_result.get("missing_skills", [])

    related_skills = matching_result.get(
        "related_skills",
        matching_result.get("semantic_matches", [])
    )

    required_gaps = []
    preferred_gaps = []

    for skill in missing_skills:
        skill_type = (
            skill.get("skill_type") or "preferred"
        ).strip().lower()

        priority = _get_priority(skill)

        gap = {
            "skill_name": skill.get("skill_name"),
            "category": skill.get("category"),
            "skill_type": skill_type,
            "importance": skill.get("importance", 1),
            "priority": priority,
            "learning_guidance": _get_learning_guidance(
                skill.get("category")
            ),
        }

        if skill_type == "required":
            required_gaps.append(gap)
        else:
            preferred_gaps.append(gap)

    # Sort skills by importance, from highest to lowest.
    required_gaps.sort(
        key=lambda item: item["importance"],
        reverse=True
    )

    preferred_gaps.sort(
        key=lambda item: item["importance"],
        reverse=True
    )

    # Combine all gaps, with required skills first.
    prioritized_gaps = required_gaps + preferred_gaps

    # Connect related skills to missing job skills.
    related_skill_insights = []

    for related in related_skills:
        related_skill_insights.append({
            "existing_skill": related.get("resume_skill"),
            "target_skill": related.get("job_skill"),
            "relationship": related.get("relationship"),
            "description": related.get("description"),
            "similarity_score": related.get("similarity_score"),
            "message": (
                f"Your experience with {related.get('resume_skill')} "
                f"may help you understand {related.get('job_skill')}, "
                "but it does not count as an exact skill match."
            ),
        })

    return {
        "total_gap_count": len(missing_skills),
        "required_gap_count": len(required_gaps),
        "preferred_gap_count": len(preferred_gaps),
        "required_gaps": required_gaps,
        "preferred_gaps": preferred_gaps,
        "prioritized_gaps": prioritized_gaps,
        "related_skill_insights": related_skill_insights,
    }
