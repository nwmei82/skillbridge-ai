
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()


def generate_embedding(text: str) -> list[float]:
    """
    Convert text into a numerical embedding vector
    using Gemini Embedding API.
    """

    if not text or not text.strip():
        raise ValueError("Text cannot be empty.")

    api_key = os.getenv("GEMINI_API_KEY")
    model_name = os.getenv(
        "GEMINI_EMBEDDING_MODEL",
        "gemini-embedding-001",
    )

    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set in .env")

    try:
        with genai.Client(api_key=api_key) as client:
            response = client.models.embed_content(
                model=model_name,
                contents=text.strip(),
                config=types.EmbedContentConfig(
                    task_type="SEMANTIC_SIMILARITY",
                    output_dimensionality=768,
                ),
            )

        if not response.embeddings:
            raise RuntimeError("Gemini returned empty embeddings.")

        embedding = response.embeddings[0].values

        return list(embedding)

    except Exception as error:
        raise RuntimeError(
            f"Failed to generate embedding: {error}"
        ) from error
