
import unittest

from app.services.learning_roadmap_service import (
    generate_learning_roadmap,
)


class TestLearningRoadmapService(unittest.TestCase):

    def setUp(self):
        self.skill_gap_analysis = {
            "required_gaps": [
                {
                    "skill_name": "REST API",
                    "skill_type": "required",
                    "priority": "high",
                    "importance": 3,
                    "category": "Backend",
                },
                {
                    "skill_name": "Docker",
                    "skill_type": "required",
                    "priority": "high",
                    "importance": 2,
                    "category": "DevOps",
                },
            ],
            "preferred_gaps": [
                {
                    "skill_name": "FastAPI",
                    "skill_type": "preferred",
                    "priority": "medium",
                    "importance": 2,
                    "category": "Backend",
                },
                {
                    "skill_name": "Redis",
                    "skill_type": "preferred",
                    "priority": "medium",
                    "importance": 1,
                    "category": "Database",
                },
                {
                    "skill_name": "CI/CD",
                    "skill_type": "preferred",
                    "priority": "medium",
                    "importance": 1,
                    "category": "DevOps",
                },
            ],
            "related_skill_insights": [
                {
                    "existing_skill": "Express.js",
                    "target_skill": "FastAPI",
                    "relationship": "alternative_framework",
                    "description": (
                        "Both frameworks are used to build backend APIs."
                    ),
                    "similarity_score": 0.928,
                }
            ],
        }

    def test_required_skills_come_before_preferred(self):
        result = generate_learning_roadmap(
            self.skill_gap_analysis
        )

        steps = result["learning_steps"]

        required_steps = [
            step for step in steps
            if step["skill_type"] == "required"
        ]

        preferred_steps = [
            step for step in steps
            if step["skill_type"] == "preferred"
        ]

        self.assertEqual(len(required_steps), 2)
        self.assertEqual(len(preferred_steps), 3)

        last_required_step = max(
            step["step"] for step in required_steps
        )

        first_preferred_step = min(
            step["step"] for step in preferred_steps
        )

        self.assertLess(
            last_required_step,
            first_preferred_step,
        )

    def test_correct_learning_step_counts(self):
        result = generate_learning_roadmap(
            self.skill_gap_analysis
        )

        self.assertEqual(
            result["total_learning_steps"], 5
        )
        self.assertEqual(
            result["required_step_count"], 2
        )
        self.assertEqual(
            result["preferred_step_count"], 3
        )

    def test_required_skills_are_sorted_by_importance(self):
        result = generate_learning_roadmap(
            self.skill_gap_analysis
        )

        steps = result["learning_steps"]

        self.assertEqual(
            steps[0]["skill_name"], "REST API"
        )
        self.assertEqual(
            steps[1]["skill_name"], "Docker"
        )

    def test_related_skill_is_included_as_learning_context(self):
        result = generate_learning_roadmap(
            self.skill_gap_analysis
        )

        fastapi_step = next(
            step
            for step in result["learning_steps"]
            if step["skill_name"] == "FastAPI"
        )

        related_skills = fastapi_step["related_skills"]

        self.assertEqual(len(related_skills), 1)
        self.assertEqual(
            related_skills[0]["existing_skill"],
            "Express.js",
        )
        self.assertEqual(
            related_skills[0]["relationship"],
            "alternative_framework",
        )

    def test_skill_specific_learning_topics(self):
        result = generate_learning_roadmap(
            self.skill_gap_analysis
        )

        rest_api_step = result["learning_steps"][0]

        self.assertIn(
            "REST API Principles",
            rest_api_step["topics"],
        )

        self.assertIsNotNone(
            rest_api_step["practice_task"]
        )

    def test_unknown_skill_uses_default_learning_path(self):
        analysis = {
            "required_gaps": [
                {
                    "skill_name": "GraphQL",
                    "skill_type": "required",
                    "priority": "high",
                    "importance": 1,
                    "category": "Backend",
                }
            ],
            "preferred_gaps": [],
            "related_skill_insights": [],
        }

        result = generate_learning_roadmap(analysis)

        step = result["learning_steps"][0]

        self.assertEqual(
            step["skill_name"], "GraphQL"
        )
        self.assertIn(
            "Fundamental Concepts",
            step["topics"],
        )

    def test_empty_gaps_returns_empty_roadmap(self):
        analysis = {
            "required_gaps": [],
            "preferred_gaps": [],
            "related_skill_insights": [],
        }

        result = generate_learning_roadmap(analysis)

        self.assertEqual(
            result["total_learning_steps"], 0
        )
        self.assertEqual(
            result["required_step_count"], 0
        )
        self.assertEqual(
            result["preferred_step_count"], 0
        )
        self.assertEqual(
            result["learning_steps"], []
        )


if __name__ == "__main__":
    unittest.main()
