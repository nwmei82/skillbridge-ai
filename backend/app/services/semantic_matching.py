
import math

from app.services.embedding_service import generate_embedding


def cosine_similarity(
    vector_a: list[float],
    vector_b: list[float],
) -> float:
    """
    Calculate cosine similarity between two embedding vectors.
    """

    if not vector_a or not vector_b:
        raise ValueError("Vectors cannot be empty.")

    if len(vector_a) != len(vector_b):
        raise ValueError("Vectors must have the same dimensions.")

    dot_product = sum(
        a * b for a, b in zip(vector_a, vector_b)
    )

    norm_a = math.sqrt(sum(a * a for a in vector_a))
    norm_b = math.sqrt(sum(b * b for b in vector_b))

    if norm_a == 0 or norm_b == 0:
        raise ValueError("Vectors cannot have zero magnitude.")

    similarity = dot_product / (norm_a * norm_b)

    return similarity


def compare_texts(
    text_a: str,
    text_b: str,
) -> float:
    """
    Generate embeddings for two texts
    and compare their semantic similarity.
    """

    if not text_a or not text_a.strip():
        raise ValueError("First text cannot be empty.")

    if not text_b or not text_b.strip():
        raise ValueError("Second text cannot be empty.")

    embedding_a = generate_embedding(text_a)
    embedding_b = generate_embedding(text_b)

    return cosine_similarity(embedding_a, embedding_b)
