
import re


# --------------------------------------------------
# SKILL CATEGORIES
# --------------------------------------------------

SKILL_CATEGORIES = {
    "programming_languages": [
        "Python", "Java", "JavaScript", "TypeScript",
        "C", "C++", "C#", "R"
    ],

    "frameworks": [
        "Flask", "FastAPI", "Django", "Spring Boot",
        "React", "Node.js", "Express.js"
    ],

    "databases": [
        "MySQL", "MongoDB", "SQLite", "PostgreSQL",
        "SQL", "Redis"
    ],

    "machine_learning": [
        "Machine Learning", "Deep Learning",
        "Generative AI", "Artificial Intelligence",
        "NLP", "Computer Vision", "RAG", "LLMs",
        "LSTM", "CNN", "ANN", "XGBoost"
    ],

    "libraries": [
        "NumPy", "Pandas", "Scikit-learn",
        "TensorFlow", "Keras", "PyTorch",
        "OpenCV", "Matplotlib", "Seaborn",
        "LangChain", "Hugging Face",
        "Transformers", "FAISS"
    ],

    "tools": [
        "Git", "GitHub", "Docker", "Docker Hub",
        "Postman", "Jupyter", "VS Code",
        "GitHub Actions", "Power BI", "Excel",
        "Apache Spark", "PySpark"
    ],

    "cloud": [
        "AWS EC2", "AWS S3", "AWS",
        "Azure", "Google Cloud"
    ],

    "web_technologies": [
        "HTML5", "CSS3", "REST APIs",
        "JSON", "API Development", "API Testing"
    ]
}


# --------------------------------------------------
# SKILL ALIASES
# Canonical skill: accepted alternative names
# --------------------------------------------------

SKILL_ALIASES = {
    "React": [
        "React.js",
        "ReactJS"
    ],

    "HTML5": [
        "HTML"
    ],

    "CSS3": [
        "CSS"
    ],

    "REST APIs": [
        "REST API",
        "RESTful API",
        "RESTful APIs"
    ],

    "LLMs": [
        "LLM",
        "Large Language Model",
        "Large Language Models"
    ],

    "NLP": [
        "Natural Language Processing"
    ],

    "Scikit-learn": [
        "Scikit Learn",
        "sklearn"
    ],

    "Hugging Face": [
        "HuggingFace",
        "Hugging Face Transformers"
    ],

    "LangChain": [
        "Lang Chain"
    ],

    "FAISS": [
        "Facebook AI Similarity Search"
    ],

    "Node.js": [
        "NodeJS"
    ],

    "Express.js": [
        "ExpressJS"
    ],

    "NumPy": [
        "Numpy"
    ],

    "PyTorch": [
        "Torch"
    ],

    "VS Code": [
        "Visual Studio Code"
    ]
}


# --------------------------------------------------
# TEXT NORMALIZATION
# --------------------------------------------------

def normalize_text(text: str) -> str:
    """Normalize text for consistent skill matching."""

    if not isinstance(text, str):
        return ""

    return re.sub(
        r"\s+",
        " ",
        text.lower()
    ).strip()


# --------------------------------------------------
# COMPLETE SKILL MATCHING
# --------------------------------------------------

def contains_skill(text: str, skill: str) -> bool:
    """Check for a complete skill term."""

    if not text or not skill:
        return False

    pattern = (
        r"(?<![a-zA-Z0-9])"
        + re.escape(skill)
        + r"(?![a-zA-Z0-9])"
    )

    return bool(
        re.search(
            pattern,
            text,
            re.IGNORECASE
        )
    )


# --------------------------------------------------
# SKILL VARIATION MATCHING
# --------------------------------------------------

def find_skill_match(
    resume_text: str,
    canonical_skill: str
) -> bool:
    """Check canonical skill name and its aliases."""

    variations = [
        canonical_skill
    ]

    variations.extend(
        SKILL_ALIASES.get(canonical_skill, [])
    )

    return any(
        contains_skill(resume_text, variation)
        for variation in variations
    )


# --------------------------------------------------
# SKILL EXTRACTION
# --------------------------------------------------

def extract_skills(resume_text: str) -> dict:
    """
    Extract and normalize technical skills.

    Features:
    1. Alias normalization
    2. Duplicate removal
    3. Category-wise extraction
    4. Case-insensitive matching
    5. Complete phrase matching
    6. AWS service normalization
    """

    extracted_skills = {
        category: []
        for category in SKILL_CATEGORIES
    }

    if not isinstance(resume_text, str) or not resume_text.strip():
        return extracted_skills

    normalized_resume = normalize_text(resume_text)

    globally_found = set()

    for category, skills in SKILL_CATEGORIES.items():

        for skill in skills:

            if skill in globally_found:
                continue

            if find_skill_match(
                normalized_resume,
                skill
            ):

                extracted_skills[category].append(skill)
                globally_found.add(skill)

    # --------------------------------------------------
    # AWS NORMALIZATION
    # --------------------------------------------------

    aws_services_found = (
        "AWS EC2" in globally_found
        or "AWS S3" in globally_found
    )

    if aws_services_found:
        extracted_skills["cloud"] = [
            skill
            for skill in extracted_skills["cloud"]
            if skill != "AWS"
        ]

    return extracted_skills
