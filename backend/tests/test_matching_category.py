
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app.services.matching_engine import match_skills


def create_skill(
    skill_id,
    name,
    category,
    importance=1,
    skill_type="preferred",
):
    return SimpleNamespace(
        id=skill_id,
        skill_name=name,
        normalized_name=name,
        category=category,
        skill_category=category,
        importance=importance,
        skill_type=skill_type,
    )


class TestMatchingCategory(unittest.TestCase):

    @patch("app.services.matching_engine.get_or_create_skill_embedding")
    def test_different_categories_are_not_related(
        self,
        mock_embedding,
    ):
        resume_skills = [
            create_skill(1, "Bootstrap", "Frontend Framework")
        ]

        job_skills = [
            create_skill(2, "Docker", "DevOps", importance=2)
        ]

        result = match_skills(
            db=None,
            resume_skills=resume_skills,
            job_skills=job_skills,
        )

        self.assertEqual(result["related_skill_count"], 0)
        self.assertEqual(result["matched_count"], 0)
        self.assertEqual(result["missing_count"], 1)
        self.assertEqual(result["match_percentage"], 0.0)

        # Different categories should not generate embeddings.
        mock_embedding.assert_not_called()

    @patch(
        "app.services.matching_engine.cosine_similarity",
        return_value=0.90,
    )
    @patch(
        "app.services.matching_engine.get_or_create_skill_embedding",
        return_value=[0.1, 0.2, 0.3],
    )
    def test_same_category_can_be_related(
        self,
        mock_embedding,
        mock_similarity,
    ):
        resume_skills = [
            create_skill(1, "Express.js", "Backend Framework")
        ]

        job_skills = [
            create_skill(
                2,
                "FastAPI",
                "Backend Framework",
                importance=2,
            )
        ]

        result = match_skills(
            db=None,
            resume_skills=resume_skills,
            job_skills=job_skills,
        )

        self.assertEqual(result["related_skill_count"], 1)
        self.assertEqual(result["matched_count"], 0)
        self.assertEqual(result["missing_count"], 1)

        # Related skills must not increase the score.
        self.assertEqual(result["match_percentage"], 0.0)

        self.assertEqual(
            result["related_skills"][0]["match_type"],
            "related",
        )

        self.assertEqual(mock_embedding.call_count, 2)
        mock_similarity.assert_called_once()

    def test_exact_match_still_works(self):
        resume_skills = [
            create_skill(1, "Python", "Programming Language")
        ]

        job_skills = [
            create_skill(
                2,
                "Python",
                "Programming Language",
                importance=2,
            )
        ]

        result = match_skills(
            db=None,
            resume_skills=resume_skills,
            job_skills=job_skills,
        )

        self.assertEqual(result["matched_count"], 1)
        self.assertEqual(result["exact_match_count"], 1)
        self.assertEqual(result["match_percentage"], 100.0)


if __name__ == "__main__":
    unittest.main()
