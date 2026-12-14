
from app.services.embedding_service import generate_embedding
from app.services.semantic_matching import cosine_similarity


DEFAULT_SIMILARITY_THRESHOLD = 0.75


def _get_skill_text(skill) -> str:
    """
    Build text for embedding generation.
    Include category when available to provide more context.
    """

    skill_name = skill.skill_name.strip()

    category = (
        getattr(skill, "category", None)
        or getattr(skill, "skill_category", None)
    )

    if category:
        return f"{skill_name} - {category}"

    return skill_name


def match_skills(
    resume_skills: list,
    job_skills: list,
    similarity_threshold: float = DEFAULT_SIMILARITY_THRESHOLD,
) -> dict:
    """
    Match Resume Skills against Job Requirements.

    Matching priority:
    1. Exact Match using normalized_name
    2. Semantic Match using Gemini Embeddings
    3. Unmatched Job Skills become Missing Skills

    Each Resume Skill can only be assigned once.
    """

    if not 0 <= similarity_threshold <= 1:
        raise ValueError("Similarity threshold must be between 0 and 1.")

    matched_skills = []
    semantic_matches = []
    missing_skills = []

    used_resume_ids = set()
    used_job_ids = set()

    # --------------------------------
    # 1. Exact Matching
    # --------------------------------

    for job_skill in job_skills:
        for resume_skill in resume_skills:

            if resume_skill.id in used_resume_ids:
                continue

            if (
                job_skill.normalized_name
                == resume_skill.normalized_name
            ):
                matched_skills.append({
                    "resume_skill": resume_skill.skill_name,
                    "job_skill": job_skill.skill_name,
                    "match_type": "exact",
                    "similarity_score": 1.0,
                    "importance": job_skill.importance,
                    "skill_type": job_skill.skill_type,
                })

                used_resume_ids.add(resume_skill.id)
                used_job_ids.add(job_skill.id)

                break

    # --------------------------------
    # 2. Prepare unmatched skills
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
    # 3. Generate embeddings
    # --------------------------------

    resume_embeddings = {}

    for skill in remaining_resume_skills:
        resume_embeddings[skill.id] = generate_embedding(
            _get_skill_text(skill)
        )

    job_embeddings = {}

    for skill in remaining_job_skills:
        job_embeddings[skill.id] = generate_embedding(
            _get_skill_text(skill)
        )

    # --------------------------------
    # 4. Calculate semantic similarities
    # --------------------------------

    candidate_matches = []

    for job_skill in remaining_job_skills:
        for resume_skill in remaining_resume_skills:

            score = cosine_similarity(
                resume_embeddings[resume_skill.id],
                job_embeddings[job_skill.id],
            )

            if score >= similarity_threshold:
                candidate_matches.append({
                    "resume_skill": resume_skill,
                    "job_skill": job_skill,
                    "score": score,
                })

    # --------------------------------
    # 5. Select best unique matches
    # --------------------------------

    candidate_matches.sort(
        key=lambda item: item["score"],
        reverse=True,
    )

    for candidate in candidate_matches:

        resume_skill = candidate["resume_skill"]
        job_skill = candidate["job_skill"]

        if resume_skill.id in used_resume_ids:
            continue

        if job_skill.id in used_job_ids:
            continue

        semantic_matches.append({
            "resume_skill": resume_skill.skill_name,
            "job_skill": job_skill.skill_name,
            "match_type": "semantic",
            "similarity_score": round(candidate["score"], 4),
            "importance": job_skill.importance,
            "skill_type": job_skill.skill_type,
        })

        used_resume_ids.add(resume_skill.id)
        used_job_ids.add(job_skill.id)

    # --------------------------------
    # 6. Identify missing skills
    # --------------------------------

    for job_skill in job_skills:

        if job_skill.id not in used_job_ids:
            missing_skills.append({
                "skill_name": job_skill.skill_name,
                "normalized_name": job_skill.normalized_name,
                "importance": job_skill.importance,
                "skill_type": job_skill.skill_type,
            })

    # --------------------------------
    # 7. Calculate summary
    # --------------------------------

    total_job_skills = len(job_skills)

    total_matched = (
        len(matched_skills) + len(semantic_matches)
    )

    match_percentage = (
        round(total_matched / total_job_skills * 100, 2)
        if total_job_skills > 0
        else 0.0
    )

    return {
        "total_resume_skills": len(resume_skills),
        "total_job_skills": total_job_skills,
        "matched_count": total_matched,
        "exact_match_count": len(matched_skills),
        "semantic_match_count": len(semantic_matches),
        "missing_count": len(missing_skills),
        "match_percentage": match_percentage,
        "matched_skills": matched_skills,
        "semantic_matches": semantic_matches,
        "missing_skills": missing_skills,
    }
