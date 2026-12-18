
import unittest
from unittest.mock import patch

from app.services.gemini import analyze_resume


SAMPLE_RESUME = """
MEI SAMPLE

Backend Developer

Technical Skills:
Python, FastAPI, PostgreSQL, Node.js, TypeScript

Experience:
Backend Developer Intern

- Developed REST APIs using Node.js and Express.
- Worked with PostgreSQL databases.
- Built backend applications using TypeScript.

Education:
Bachelor of Science in Computer Science
"""


class TestGeminiService(unittest.TestCase):

    @patch("app.services.gemini.ResumeAnalysis.model_validate_json")
    @patch("app.services.gemini.genai.Client")
    @patch.dict("os.environ", {"GEMINI_API_KEY": "test-api-key"})
    def test_analyze_resume_success(
        self,
        mock_client,
        mock_validate,
    ):
        # Mock Gemini response.
        expected_result = object()

        mock_response = mock_client.return_value.__enter__.return_value
        mock_response.models.generate_content.return_value.text = (
            '{"mock": "response"}'
        )

        mock_validate.return_value = expected_result

        # Call service.
        result = analyze_resume(SAMPLE_RESUME)

        # Verify result.
        self.assertIs(result, expected_result)

        # Verify Gemini was called once.
        mock_response.models.generate_content.assert_called_once()

        # Verify JSON was passed to the model validator.
        mock_validate.assert_called_once_with(
            '{"mock": "response"}'
        )

    def test_empty_resume_raises_value_error(self):
        with self.assertRaises(ValueError):
            analyze_resume("")

    def test_whitespace_resume_raises_value_error(self):
        with self.assertRaises(ValueError):
            analyze_resume("   ")


if __name__ == "__main__":
    unittest.main()
