
import unittest

from backend.app.services.resume_scorer import calculate_resume_score
from backend.app.services.skill_extractor import extract_skills
from backend.app.services.education_extractor import extract_education
from backend.app.services.experience_extractor import extract_experience
from backend.app.services.project_extractor import extract_projects


class TestResumeAnalyzer(unittest.TestCase):

    def test_empty_resume(self):
        self.assertEqual(extract_skills(""), {
            category: [] for category in [
                "programming_languages",
                "frameworks",
                "databases",
                "machine_learning",
                "libraries",
                "tools",
                "cloud",
                "web_technologies"
            ]
        })

        self.assertEqual(extract_education(""), [])
        self.assertEqual(extract_experience(""), [])
        self.assertEqual(extract_projects(""), [])

    def test_fresher_resume(self):
        resume = """
        DHANANJAY CHAUDHARI
        B.E. AIML | Fresher

        PROFILE SUMMARY
        Entry-level Python Developer.

        TECHNICAL SKILLS
        Python, Flask, FastAPI, MySQL, Git

        PROJECTS
        Stock Price Prediction
        Built a prediction application using Python and LSTM.

        EDUCATION
        B.E. Artificial Intelligence and Machine Learning
        """

        experience = extract_experience(resume)
        education = extract_education(resume)
        projects = extract_projects(resume)

        self.assertEqual(experience, [])
        self.assertGreaterEqual(len(education), 1)
        self.assertGreaterEqual(len(projects), 1)

    def test_experienced_resume(self):
        resume = """
        PROFESSIONAL EXPERIENCE

        Python Developer | ABC Technologies | 2023 - 2025
        Developed REST APIs using Python and FastAPI.
        Worked with MySQL databases.

        EDUCATION
        B.E. Computer Engineering | XYZ College | 2019 - 2023
        """

        experience = extract_experience(resume)

        self.assertGreaterEqual(len(experience), 1)
        self.assertIn("Python Developer", experience[0]["details"])

    def test_internship_resume(self):
        resume = """
        INTERNSHIP EXPERIENCE

        Python Developer Intern | Tech Solutions | 2024 - 2025
        Developed Python scripts and REST APIs.
        Worked with FastAPI and MySQL.

        EDUCATION
        B.E. Computer Engineering
        """

        experience = extract_experience(resume)

        self.assertGreaterEqual(len(experience), 1)
        self.assertIn("Python Developer Intern", experience[0]["details"])

    def test_incomplete_resume(self):
        resume = """
        DHANANJAY CHAUDHARI

        PROFILE SUMMARY
        Python Developer looking for an entry-level opportunity.

        TECHNICAL SKILLS
        Python, Flask, MySQL
        """

        education = extract_education(resume)
        experience = extract_experience(resume)
        projects = extract_projects(resume)

        self.assertEqual(education, [])
        self.assertEqual(experience, [])
        self.assertEqual(projects, [])

    def test_fresher_resume_score(self):
        analysis = {
            "total_skills": 10,
            "skills": {
                "programming_languages": ["Python", "Java"],
                "frameworks": ["Flask"]
            },
            "education": [
                {
                    "qualification": "B.E.",
                    "institution_or_details": "B.E. Computer Engineering"
                }
            ],
            "experience": [],
            "projects": [
                {
                    "project_name": "Resume Analyzer",
                    "description": "Built a resume analyzer using Python.",
                    "technologies": ["Python", "FastAPI"]
                }
            ]
        }

        resume_text = """
        Fresher
        Profile Summary
        Technical Skills
        Education
        Projects
        """

        result = calculate_resume_score(analysis, resume_text)

        self.assertGreater(result["total_score"], 0)
        self.assertLessEqual(result["total_score"], 100)
        self.assertEqual(
            result["score_breakdown"]["experience"]["score"], 0
        )
        self.assertEqual(result["profile_type"], "fresher")

        self.assertEqual(
    result["score_breakdown"]["projects"]["maximum"], 40
        )

    def test_experienced_resume_score(self):
        analysis = {
            "total_skills": 15,
            "skills": {
                "programming_languages": ["Python", "Java"],
                "frameworks": ["FastAPI", "Django"]
            },
            "education": [
                {
                    "qualification": "B.E.",
                    "institution_or_details": "B.E. Computer Engineering"
                }
            ],
            "experience": [
                {
                    "details": "Python Developer",
                    "description": "Developed REST APIs.",
                    "years": ["2023", "2025"]
                },
                {
                    "details": "Backend Developer",
                    "description": "Worked with databases.",
                    "years": ["2022", "2023"]
                }
            ],
            "projects": [
                {
                    "project_name": "API Development",
                    "description": "Built REST APIs using FastAPI.",
                    "technologies": ["Python", "FastAPI"]
                }
            ]
        }

        resume_text = """
        PROFESSIONAL SUMMARY
        TECHNICAL SKILLS
        EDUCATION
        PROFESSIONAL EXPERIENCE
        PROJECTS
        """

        result = calculate_resume_score(analysis, resume_text)

        self.assertGreater(result["total_score"], 0)
        self.assertLessEqual(result["total_score"], 100)

        self.assertEqual(
            result["score_breakdown"]["experience"]["score"], 20
        )

        self.assertEqual(result["profile_type"], "experienced")

    def test_empty_analysis_score(self):
        analysis = {
            "total_skills": 0,
            "skills": {},
            "education": [],
            "experience": [],
            "projects": []
        }

        resume_text = "Some resume text without any sections."

        result = calculate_resume_score(analysis, resume_text)

        self.assertEqual(result["total_score"], 0)
        self.assertEqual(result["maximum_score"], 100)



if __name__ == "__main__":
    unittest.main()
