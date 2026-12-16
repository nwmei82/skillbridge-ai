
from app.services.embedding_cache_service import (
    get_or_create_skill_embedding,
)
from app.services.semantic_matching import cosine_similarity
from app.services.skill_taxonomy import (
    normalize_skill,
    get_skill_category,
)
from app.services.skill_relationships import (
    get_skill_relationship,
)


DEFAULT_SIMILARITY_THRESHOLD = 0.75


# --------------------------------
# 1. Skill Normalization
# --------------------------------

SKILL_ALIASES = {
    "postgresql database": "postgresql",
    "postgres database": "postgresql",
    "nodejs": "node.js",
    "node js": "node.js",
    "express": "express.js",
    "restful api": "rest api",
    "restful apis": "rest api",
    "rest api development": "rest api",
    "rest api development skills": "rest api",
}


def _normalize_skill_name(name: str) -> str:

    if not name or not name.strip():
        return ""

    normalized = name.strip().casefold()

    normalized = SKILL_ALIASES.get(
        normalized,
        normalized,
    )

    return normalize_skill(normalized).casefold()


def _get_skill_category(skill) -> str | None:

    category = get_skill_category(skill.skill_name)

    if category:
        return category.strip().casefold()

    category = (
        getattr(skill, "category", None)
        or getattr(skill, "skill_category", None)
    )

    return category.strip().casefold() if category else None


# --------------------------------
# 2. Matching Engine
# --------------------------------

def match_skills(
    db,
    resume_skills: list,
    job_skills: list,
    similarity_threshold: float = DEFAULT_SIMILARITY_THRESHOLD,
) -> dict:

    if not 0 <= similarity_threshold <= 1:
        raise ValueError(
            "Similarity threshold must be between 0 and 1."
        )

    matched_skills = []
    related_skills = []
    missing_skills = []

    used_resume_ids = set()
    used_job_ids = set()

    # --------------------------------
    # 3. Exact / Alias Matching
    # --------------------------------

    for job_skill in job_skills:

        job_normalized = _normalize_skill_name(
            job_skill.normalized_name
        )

        for resume_skill in resume_skills:

            if resume_skill.id in used_resume_ids:
                continue

            resume_normalized = _normalize_skill_name(
                resume_skill.normalized_name
            )

            if job_normalized == resume_normalized:

                original_job_name = (
                    job_skill.normalized_name.strip().casefold()
                )
                original_resume_name = (
                    resume_skill.normalized_name.strip().casefold()
                )

                matched_skills.append({
                    "resume_skill": resume_skill.skill_name,
                    "job_skill": job_skill.skill_name,
                    "match_type": (
                        "exact"
                        if original_job_name == original_resume_name
                        else "alias"
                    ),
                    "similarity_score": 1.0,
                    "importance": job_skill.importance,
                    "skill_type": job_skill.skill_type,
                })

                used_resume_ids.add(resume_skill.id)
                used_job_ids.add(job_skill.id)

                break

    # --------------------------------
    # 4. Prepare Remaining Skills
    # --------------------------------

    remaining_resume_skills = [
        skill for skill in resume_skills
        if skill.id not in used_resume_ids
    ]

    remaining_job_skills = [
        skill for skill in job_skills
        if skill.id not in used_job_ids
    ]

    # --------------------------------
    # 5. Build Valid Relationship Pairs
    # --------------------------------

    resume_categories = {
        skill.id: _get_skill_category(skill)
        for skill in remaining_resume_skills
    }

    job_categories = {
        skill.id: _get_skill_category(skill)
        for skill in remaining_job_skills
    }

    relationship_pairs = []

    for job_skill in remaining_job_skills:

        for resume_skill in remaining_resume_skills:

            resume_category = resume_categories[resume_skill.id]
            job_category = job_categories[job_skill.id]

            # Both skills must have the same category.
            if not resume_category or not job_category:
                continue

            if resume_category != job_category:
                continue

            # Both skills must exist in Relationship Mapping.
            relationship = get_skill_relationship(
                resume_skill.skill_name,
                job_skill.skill_name,
            )

            if relationship is None:
                continue

            relationship_pairs.append({
                "resume_skill": resume_skill,
                "job_skill": job_skill,
                "relationship": relationship,
            })

    # --------------------------------
    # 6. Get Embeddings from Cache
    # --------------------------------

    resume_embeddings = {}
    job_embeddings = {}

    # Only generate embeddings for valid relationship pairs.
    for pair in relationship_pairs:

        resume_skill = pair["resume_skill"]
        job_skill = pair["job_skill"]

        if resume_skill.id not in resume_embeddings:

            resume_embeddings[resume_skill.id] = (
                get_or_create_skill_embedding(
                    db=db,
                    normalized_name=_normalize_skill_name(
                        resume_skill.normalized_name
                    ),
                    category=resume_categories[resume_skill.id],
                )
            )

        if job_skill.id not in job_embeddings:

            job_embeddings[job_skill.id] = (
                get_or_create_skill_embedding(
                    db=db,
                    normalized_name=_normalize_skill_name(
                        job_skill.normalized_name
                    ),
                    category=job_categories[job_skill.id],
                )
            )

    # --------------------------------
    # 7. Find Related Skills
    # --------------------------------

    for job_skill in remaining_job_skills:

        candidates = []

        for pair in relationship_pairs:

            if pair["job_skill"].id != job_skill.id:
                continue

            resume_skill = pair["resume_skill"]
            relationship = pair["relationship"]

            score = cosine_similarity(
                resume_embeddings[resume_skill.id],
                job_embeddings[job_skill.id],
            )

            if score >= similarity_threshold:

                candidates.append({
                    "resume_skill": resume_skill.skill_name,
                    "job_skill": job_skill.skill_name,
                    "similarity_score": round(score, 4),
                    "importance": job_skill.importance,
                    "skill_type": job_skill.skill_type,
                    "match_type": "related",
                    "category": job_categories[job_skill.id],
                    "relationship": relationship["relationship"],
                    "description": relationship["description"],
                })

        if candidates:

            candidates.sort(
                key=lambda item: item["similarity_score"],
                reverse=True,
            )

            related_skills.append(candidates[0])

    # --------------------------------
    # 8. Identify Missing Skills
    # --------------------------------

    for job_skill in job_skills:

        if job_skill.id not in used_job_ids:

            missing_skills.append({
                "skill_name": job_skill.skill_name,
                "normalized_name": job_skill.normalized_name,
                "category": _get_skill_category(job_skill),
                "importance": job_skill.importance,
                "skill_type": job_skill.skill_type,
            })

    # --------------------------------
    # 9. Weighted Scoring
    # --------------------------------

    total_job_skills = len(job_skills)

    total_weight = sum(
        max(0, skill.importance)
        for skill in job_skills
    )

    matched_weight = sum(
        max(0, item["importance"])
        for item in matched_skills
    )

    match_percentage = (
        round(matched_weight / total_weight * 100, 2)
        if total_weight > 0
        else 0.0
    )

    total_matched = len(matched_skills)

    # --------------------------------
    # 10. Return Result
    # --------------------------------

    return {
        "total_resume_skills": len(resume_skills),
        "total_job_skills": total_job_skills,

        "matched_count": total_matched,

        "exact_match_count": sum(
            1 for item in matched_skills
            if item["match_type"] == "exact"
        ),

        "alias_match_count": sum(
            1 for item in matched_skills
            if item["match_type"] == "alias"
        ),

        "semantic_match_count": 0,
        "related_skill_count": len(related_skills),

        "missing_count": len(missing_skills),

        "match_percentage": match_percentage,

        "matched_skills": matched_skills,
        "semantic_matches": related_skills,
        "related_skills": related_skills,
        "missing_skills": missing_skills,
    }
