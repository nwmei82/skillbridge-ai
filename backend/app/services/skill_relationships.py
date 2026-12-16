
"""
Skill Relationship Mapping

Responsibilities:
1. Define known relationships between different skills.
2. Classify relationships by type.
3. Prevent embedding similarity alone from deciding
   whether two skills are related.
"""

from app.services.skill_taxonomy import normalize_skill


# --------------------------------
# 1. Known Skill Relationships
# --------------------------------

SKILL_RELATIONSHIPS = {
    ("express.js", "fastapi"): {
        "relationship": "alternative_framework",
        "description": (
            "Different backend frameworks "
            "used to build APIs and web applications."
        ),
    },

    ("mysql", "postgresql"): {
        "relationship": "alternative_database",
        "description": (
            "Relational database management systems."
        ),
    },

    ("javascript", "typescript"): {
        "relationship": "related_language",
        "description": (
            "TypeScript extends JavaScript with static typing."
        ),
    },

    ("docker", "kubernetes"): {
        "relationship": "related_devops_tools",
        "description": (
            "Tools commonly used in containerized environments."
        ),
    },
}


# --------------------------------
# 2. Normalize Relationship Key
# --------------------------------

def _normalize_relationship_key(
    skill_a: str,
    skill_b: str,
) -> tuple[str, str]:

    normalized_a = normalize_skill(skill_a).casefold()
    normalized_b = normalize_skill(skill_b).casefold()

    return tuple(sorted((normalized_a, normalized_b)))


# --------------------------------
# 3. Get Skill Relationship
# --------------------------------

def get_skill_relationship(
    skill_a: str,
    skill_b: str,
) -> dict | None:
    """
    Return relationship information if the skill pair
    exists in the curated relationship mapping.

    Return None if no known relationship exists.
    """

    if not skill_a or not skill_b:
        return None

    if skill_a.strip().casefold() == skill_b.strip().casefold():
        return None

    relationship_key = _normalize_relationship_key(
        skill_a,
        skill_b,
    )

    return SKILL_RELATIONSHIPS.get(relationship_key)
