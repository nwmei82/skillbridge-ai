
import unittest

from app.services.skill_gap_service import analyze_skill_gaps


class TestSkillGapService(unittest.TestCase):

    def setUp(self):
        self.matching_result = {
            "missing_skills": [
                {
                    "skill_name": "REST API",
                    "category": "api",
                    "importance": 2,
                    "skill_type": "required",
                },
                {
                    "skill_name": "Docker",
                    "category": "devops",
                    "importance": 2,
                    "skill_type": "required",
                },
                {
                    "skill_name": "FastAPI",
                    "category": "backend framework",
                    "importance": 1,
                    "skill_type": "preferred",
                },
                {
                    "skill_name": "Redis",
                    "category": "database",
                    "importance": 1,
                    "skill_type": "preferred",
                },
                {
                    "skill_name": "CI/CD",
                    "category": "devops",
                    "importance": 1,
                    "skill_type": "preferred",
                },
            ],
            "related_skills": [
                {
                    "resume_skill": "Express.js",
                    "job_skill": "FastAPI",
                    "similarity_score": 0.928,
                    "relationship": "alternative_framework",
                    "description": (
                        "Different backend frameworks "
                        "used to build APIs and web applications."
                    ),
                }
            ],
        }

    def test_gap_counts(self):
        result = analyze_skill_gaps(self.matching_result)

        self.assertEqual(result["total_gap_count"], 5)
        self.assertEqual(result["required_gap_count"], 2)
        self.assertEqual(result["preferred_gap_count"], 3)

    def test_required_skills_have_high_priority(self):
        result = analyze_skill_gaps(self.matching_result)

        for skill in result["required_gaps"]:
            self.assertEqual(skill["priority"], "high")

    def test_preferred_skills_have_medium_priority(self):
        result = analyze_skill_gaps(self.matching_result)

        for skill in result["preferred_gaps"]:
            self.assertEqual(skill["priority"], "medium")

    def test_related_skill_insights(self):
        result = analyze_skill_gaps(self.matching_result)

        self.assertEqual(len(result["related_skill_insights"]), 1)

        insight = result["related_skill_insights"][0]

        self.assertEqual(insight["existing_skill"], "Express.js")
        self.assertEqual(insight["target_skill"], "FastAPI")

    def test_empty_missing_skills(self):
        result = analyze_skill_gaps({
            "missing_skills": [],
            "related_skills": [],
        })

        self.assertEqual(result["total_gap_count"], 0)
        self.assertEqual(result["required_gap_count"], 0)
        self.assertEqual(result["preferred_gap_count"], 0)


if __name__ == "__main__":
    unittest.main()
