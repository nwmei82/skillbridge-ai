
import os

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.skill_embedding import SkillEmbedding
from app.services.embedding_service import generate_embedding


DEFAULT_EMBEDDING_MODEL = "gemini-embedding-001"
DEFAULT_EMBEDDING_DIMENSIONS = 768


def _normalize_cache_key(value: str | None) -> str:
    """
    Normalize skill name or category for cache lookup.
    """

    if not value or not value.strip():
        return "general"

    return value.strip().casefold()


def get_or_create_skill_embedding(
    db: Session,
    normalized_name: str,
    category: str | None = None,
) -> list[float]:
    """
    Get an existing skill embedding from database.

    If it does not exist, generate a new embedding
    using Gemini and save it to database.
    """

    if not normalized_name or not normalized_name.strip():
        raise ValueError("Skill name cannot be empty.")

    # 1. Prepare cache key
    skill_name = _normalize_cache_key(normalized_name)
    skill_category = _normalize_cache_key(category)

    model_name = os.getenv(
        "GEMINI_EMBEDDING_MODEL",
        DEFAULT_EMBEDDING_MODEL,
    )

    dimensions = DEFAULT_EMBEDDING_DIMENSIONS

    # 2. Check database cache
    cached_embedding = (
        db.query(SkillEmbedding)
        .filter(
            SkillEmbedding.normalized_name == skill_name,
            SkillEmbedding.category == skill_category,
            SkillEmbedding.model_name == model_name,
            SkillEmbedding.dimensions == dimensions,
        )
        .first()
    )

    if cached_embedding:
        return cached_embedding.embedding
    print(f"[CACHE MISS] {skill_name} - {skill_category}")

    # 3. Generate embedding only when cache is missing
    embedding_text = f"{skill_name} - {skill_category}"

    embedding = generate_embedding(embedding_text)

    # 4. Save embedding to database
    new_embedding = SkillEmbedding(
        normalized_name=skill_name,
        category=skill_category,
        model_name=model_name,
        dimensions=dimensions,
        embedding=embedding,
    )

    db.add(new_embedding)

    try:
        db.commit()
        db.refresh(new_embedding)

        return new_embedding.embedding

    except IntegrityError:
        # Another request may have inserted the same cache
        # while this request was generating the embedding.
        db.rollback()

        existing_embedding = (
            db.query(SkillEmbedding)
            .filter(
                SkillEmbedding.normalized_name == skill_name,
                SkillEmbedding.category == skill_category,
                SkillEmbedding.model_name == model_name,
                SkillEmbedding.dimensions == dimensions,
            )
            .first()
        )

        if existing_embedding:
            return existing_embedding.embedding

        raise
