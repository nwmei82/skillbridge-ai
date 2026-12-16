
import unittest

from app.services.skill_relationships import (
    get_skill_relationship,
)


class TestSkillRelationships(unittest.TestCase):

    def test_express_and_fastapi(self):
        result = get_skill_relationship(
            "Express.js",
            "FastAPI",
        )

        self.assertIsNotNone(result)
        self.assertEqual(
            result["relationship"],
            "alternative_framework",
        )

    def test_postgresql_and_mysql(self):
        result = get_skill_relationship(
            "PostgreSQL",
            "MySQL",
        )

        self.assertIsNotNone(result)
        self.assertEqual(
            result["relationship"],
            "alternative_database",
        )

    def test_javascript_and_typescript(self):
        result = get_skill_relationship(
            "JavaScript",
            "TypeScript",
        )

        self.assertIsNotNone(result)
        self.assertEqual(
            result["relationship"],
            "related_language",
        )

    def test_unrelated_skills(self):
        result = get_skill_relationship(
            "Bootstrap",
            "Docker",
        )

        self.assertIsNone(result)

    def test_same_skill(self):
        result = get_skill_relationship(
            "Python",
            "Python",
        )

        self.assertIsNone(result)


if __name__ == "__main__":
    unittest.main()
