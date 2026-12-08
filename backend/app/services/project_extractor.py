
import re



TECHNOLOGY_KEYWORDS = [
    "Python", "Java", "JavaScript", "TypeScript",
    "FastAPI", "Flask", "Django", "Spring Boot",
    "React", "HTML", "CSS",
    "MySQL", "MongoDB", "SQLite", "PostgreSQL", "SQL",
    "TensorFlow", "PyTorch", "Keras", "Scikit-learn",
    "Pandas", "NumPy", "OpenCV", "LSTM", "NLP",
    "LangChain", "Hugging Face", "FAISS", "Transformers",
    "Docker", "AWS", "Git", "GitHub", "yfinance",
    "API", "API Integration", "REST API",
    "Machine Learning", "Deep Learning"
]



PROJECT_HEADINGS = {
    "PROJECTS",
    "ACADEMIC PROJECTS",
    "PERSONAL PROJECTS",
    "PROJECT EXPERIENCE",
    "KEY PROJECTS"
}


STOP_HEADINGS = {
    "EDUCATION",
    "CERTIFICATION",
    "CERTIFICATIONS",
    "EXPERIENCE",
    "WORK EXPERIENCE",
    "PROFESSIONAL EXPERIENCE",
    "INTERNSHIP",
    "INTERNSHIPS",
    "SKILLS",
    "TECHNICAL SKILLS",
    "CORE DOMAIN EXPERTISE",
    "ACHIEVEMENTS",
    "DECLARATION"
}


ACTION_WORDS = (
    "built ", "developed ", "used ", "integrated ",
    "created ", "collected ", "tested ", "connected ",
    "worked ", "implemented ", "designed ",
    "deployed ", "configured ", "managed "
)


def clean_line(line: str) -> str:
    """Remove common bullets and numbering from a resume line."""

    line = re.sub(r"\s+", " ", line).strip()

    line = re.sub(
        r"^(?:[•●▪\-*]\s*|\d+[.)]\s*)",
        "",
        line
    )

    return line.strip()


def is_project_title(line: str) -> bool:
    """Identify likely project title lines."""

    if not line:
        return False

    lower_line = line.lower()

    if len(line) > 120:
        return False

    # Technology lists should not become project titles.
    if "|" in line:
        return False

    if lower_line.startswith(ACTION_WORDS):
        return False

    if lower_line.startswith(
        ("technologies:", "technology:", "tools used:")
    ):
        return False

    # Full sentences are usually project descriptions.
    if line.endswith((".", ";", ",")):
        return False

    return True


def extract_projects(resume_text: str) -> list:
    """
    Extract project names, descriptions and technologies.
    Supports common project section formats.
    """

    if not isinstance(resume_text, str) or not resume_text.strip():
        return []

    lines = resume_text.splitlines()

    projects = []
    project_section = False
    current_project = None

    def save_project():
        nonlocal current_project

        if not current_project:
            return

        all_text = " ".join(current_project["lines"])

        technologies = []

        for technology in TECHNOLOGY_KEYWORDS:
            pattern = (
                r"(?<!\w)"
                + re.escape(technology)
                + r"(?!\w)"
            )

            if re.search(pattern, all_text, re.IGNORECASE):
                technologies.append(technology)

        description_lines = [
            line for line in current_project["lines"]
            if "|" not in line
            and not line.lower().startswith(
                ("technologies:", "technology:", "tools used:")
            )
        ]

        projects.append({
            "project_name": current_project["name"],
            "description": " ".join(description_lines),
            "technologies": technologies,
            "raw_text": all_text
        })

        current_project = None

    for original_line in lines:

        line = re.sub(r"\s+", " ", original_line).strip()

        if not line:
            continue

        heading = clean_line(line).strip(" :").upper()

        # Start project section.
        if heading in PROJECT_HEADINGS:
            save_project()
            project_section = True
            continue

        # Stop when another major section begins.
        if project_section and heading in STOP_HEADINGS:
            save_project()
            project_section = False
            break

        if not project_section:
            continue

        cleaned = clean_line(line)

        if not cleaned:
            continue

        if is_project_title(cleaned):

            save_project()

            current_project = {
                "name": cleaned,
                "lines": []
            }

        elif current_project:
            current_project["lines"].append(cleaned)

    save_project()

    return projects
