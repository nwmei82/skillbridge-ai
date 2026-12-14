
import unittest
from unittest.mock import patch

from types import SimpleNamespace

from app.services.matching_engine import match_skills


def create_resume_skill(
    skill_id: int,
    skill_name: str,
    normalized_name: str,
    category: str | None = None,
):
    return SimpleNamespace(
        id=skill_id,
        skill_name=skill_name,
        normalized_name=normalized_name,
        category=category,
    )


def create_job_skill(
    skill_id: int,
    skill_name: str,
    normalized_name: str,
    skill_type: str = "required",
    importance: int = 2,
    skill_category: str | None = None,
):
    return SimpleNamespace(
        id=skill_id,
        skill_name=skill_name,
        normalized_name=normalized_name,
        skill_type=skill_type,
        importance=importance,
        skill_category=skill_category,
    )


class TestMatchingEngine(unittest.TestCase):

    # Test 1: Exact Match
    def test_exact_match(self):

        resume_skills = [
            create_resume_skill(1, "Python", "python"),
        ]

        job_skills = [
            create_job_skill(1, "Python", "python"),
        ]

        result = match_skills(resume_skills, job_skills)

        self.assertEqual(result["exact_match_count"], 1)
        self.assertEqual(result["semantic_match_count"], 0)
        self.assertEqual(result["missing_count"], 0)
        self.assertEqual(result["match_percentage"], 100.0)

        print("\n[PASS] Exact Match")

    # Test 2: Semantic Match
    @patch("app.services.matching_engine.generate_embedding")
    def test_semantic_match(self, mock_embedding):

        resume_skills = [
            create_resume_skill(
                1,
                "Backend Development",
                "backend development",
            ),
        ]

        job_skills = [
            create_job_skill(
                1,
                "Server-side Development",
                "server-side development",
            ),
        ]

        # Return the same vector for both texts.
        mock_embedding.return_value = [1.0, 0.0, 0.0]

        result = match_skills(
            resume_skills,
            job_skills,
        )

        self.assertEqual(result["exact_match_count"], 0)
        self.assertEqual(result["semantic_match_count"], 1)
        self.assertEqual(result["missing_count"], 0)

        self.assertEqual(
            result["semantic_matches"][0]["similarity_score"],
            1.0,
        )

        self.assertEqual(mock_embedding.call_count, 2)

        print("[PASS] Semantic Match")

    # Test 3: Missing Skill
    @patch("app.services.matching_engine.generate_embedding")
    def test_missing_skill(self, mock_embedding):

        resume_skills = [
            create_resume_skill(1, "Python", "python"),
        ]

        job_skills = [
            create_job_skill(1, "Docker", "docker"),
        ]

        # Orthogonal vectors have cosine similarity 0.
        mock_embedding.side_effect = [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
        ]

        result = match_skills(
            resume_skills,
            job_skills,
        )

        self.assertEqual(result["exact_match_count"], 0)
        self.assertEqual(result["semantic_match_count"], 0)
        self.assertEqual(result["missing_count"], 1)

        self.assertEqual(
            result["missing_skills"][0]["skill_name"],
            "Docker",
        )

        print("[PASS] Missing Skill")

    # Test 4: Empty Resume Skills
    def test_empty_resume_skills(self):

        resume_skills = []

        job_skills = [
            create_job_skill(1, "Python", "python"),
        ]

        result = match_skills(
            resume_skills,
            job_skills,
        )

        self.assertEqual(result["matched_count"], 0)
        self.assertEqual(result["missing_count"], 1)
        self.assertEqual(result["match_percentage"], 0.0)

        print("[PASS] Empty Resume Skills")

    # Test 5: Empty Job Skills
    def test_empty_job_skills(self):

        resume_skills = [
            create_resume_skill(1, "Python", "python"),
        ]

        job_skills = []

        result = match_skills(
            resume_skills,
            job_skills,
        )

        self.assertEqual(result["matched_count"], 0)
        self.assertEqual(result["missing_count"], 0)
        self.assertEqual(result["match_percentage"], 0.0)

        print("[PASS] Empty Job Skills")

    # Test 6: Invalid Threshold
    def test_invalid_threshold(self):

        with self.assertRaises(ValueError):
            match_skills(
                [],
                [],
                similarity_threshold=1.5,
            )

        print("[PASS] Invalid Threshold")


if __name__ == "__main__":
    unittest.main(verbosity=2)
