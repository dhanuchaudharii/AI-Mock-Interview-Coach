
import unittest

from backend.app.services.resume_feedback import generate_resume_feedback


class TestResumeFeedback(unittest.TestCase):

    def test_empty_analysis(self):
        analysis = {
            "skills": {},
            "education": [],
            "experience": [],
            "projects": []
        }

        result = generate_resume_feedback(
            analysis,
            "Some resume text without any sections."
        )

        self.assertIn("strengths", result)
        self.assertIn("missing_sections", result)
        self.assertIn("suggestions", result)

        self.assertIn("Technical Skills", result["missing_sections"])
        self.assertIn("Education", result["missing_sections"])
        self.assertIn("Projects", result["missing_sections"])

    def test_good_resume_feedback(self):
        analysis = {
            "resume_score": {"profile_type": "experienced"},
            "skills": {
                "programming_languages": ["Python", "Java"],
                "frameworks": ["Flask", "FastAPI"]
            },
            "education": [
                {
                    "qualification": "B.E.",
                    "institution_or_details": "ABC College"
                }
            ],
            "experience": [
                {
                    "details": "Python Developer",
                    "description": "Developed backend applications."
                }
            ],
            "projects": [
                {
                    "project_name": "Resume Analyzer",
                    "description": (
                        "Developed a resume analyzer application "
                        "to automate resume evaluation. "
                        "Improved processing efficiency by 25%."
                    ),
                    "technologies": ["Python", "FastAPI"]
                }
            ]
        }

        resume_text = """
        John Doe
        john@example.com
        9876543210

        Professional Summary
        Experienced Python developer with strong backend
        development skills and application development knowledge.

        Technical Skills
        Python Java Flask FastAPI

        Education
        B.E. ABC College

        Experience
        Python Developer

        Projects
        Resume Analyzer

        Certifications
        Python Certification
        """

        result = generate_resume_feedback(
            analysis,
            resume_text
        )

        self.assertGreater(len(result["strengths"]), 0)
        self.assertEqual(result["missing_sections"], [])

    def test_duplicate_skills_feedback(self):
        analysis = {
            "skills": {
                "programming_languages": ["Python", "Java"],
                "frameworks": ["Python", "Flask"]
            },
            "education": [],
            "experience": [],
            "projects": []
        }

        result = generate_resume_feedback(
            analysis,
            "Basic resume content."
        )

        self.assertTrue(
            any(
                "duplicate skills" in suggestion.lower()
                for suggestion in result["suggestions"]
            )
        )

    def test_weak_project_feedback(self):
        analysis = {
            "skills": {},
            "education": [],
            "experience": [],
            "projects": [
                {
                    "project_name": "My Project",
                    "description": "A simple application.",
                    "technologies": []
                }
            ]
        }

        result = generate_resume_feedback(
            analysis,
            "Basic resume content."
        )

        self.assertTrue(
            any(
                "my project" in suggestion.lower()
                for suggestion in result["suggestions"]
            )
        )

    def test_fresher_experience_feedback(self):
        analysis = {
            "resume_score": {"profile_type": "fresher"},
            "skills": {},
            "education": [],
            "experience": [],
            "projects": []
        }

        result = generate_resume_feedback(
            analysis,
            "Basic resume content."
        )

        self.assertTrue(
            any(
                "fresher" in suggestion.lower()
                for suggestion in result["suggestions"]
            )
        )

    def test_invalid_analysis(self):
        with self.assertRaises(ValueError):
            generate_resume_feedback(
                "invalid",
                "Resume content"
            )

    def test_empty_resume_text(self):
        with self.assertRaises(ValueError):
            generate_resume_feedback(
                {},
                ""
            )


if __name__ == "__main__":
    unittest.main()
