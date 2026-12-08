
import re


EXPERIENCE_HEADINGS = {
    "EXPERIENCE",
    "WORK EXPERIENCE",
    "PROFESSIONAL EXPERIENCE",
    "INTERNSHIP",
    "INTERNSHIPS",
    "INTERNSHIP EXPERIENCE",
    "EMPLOYMENT HISTORY",
    "WORK HISTORY",
    "CAREER HISTORY"
}


STOP_HEADINGS = {
    "EDUCATION",
    "ACADEMIC QUALIFICATIONS",
    "SKILLS",
    "TECHNICAL SKILLS",
    "CORE SKILLS",
    "PROJECTS",
    "ACADEMIC PROJECTS",
    "PERSONAL PROJECTS",
    "CERTIFICATIONS",
    "CERTIFICATION",
    "ACHIEVEMENTS",
    "DECLARATION",
    "PROFILE SUMMARY",
    "SUMMARY",
    "OBJECTIVE"
}


def extract_experience(resume_text: str) -> list:
    """
    Extract experience records only from actual experience sections.
    Ignore profile summaries, skills, projects and education.
    """

    if not isinstance(resume_text, str) or not resume_text.strip():
        return []

    lines = resume_text.splitlines()

    experience_details = []
    experience_section = False
    current_experience = None

    def save_experience():
        nonlocal current_experience

        if not current_experience:
            return

        details = " ".join(current_experience["lines"]).strip()

        experience_details.append({
            "details": current_experience["title"],
            "description": details,
            "years": re.findall(
                r"\b(?:19|20)\d{2}\b",
                current_experience["title"] + " " + details
            ),
            "durations": re.findall(
                r"\b\d+(?:\.\d+)?\s*(?:years?|months?)\b",
                current_experience["title"] + " " + details,
                re.IGNORECASE
            ),
            "raw_text": (
                current_experience["title"] + " " + details
            ).strip()
        })

        current_experience = None

    for original_line in lines:

        line = re.sub(r"\s+", " ", original_line).strip()

        if not line:
            continue

        heading = line.strip(" :").upper()

        if heading in EXPERIENCE_HEADINGS:
            save_experience()
            experience_section = True
            continue

        if heading in STOP_HEADINGS:
            if experience_section:
                save_experience()
                experience_section = False
            continue

        if not experience_section:
            continue

        cleaned_line = re.sub(
            r"^[•●▪\-*]\s*",
            "",
            line
        ).strip()

        if not cleaned_line:
            continue

        # A new role heading commonly contains a job title
        # and organization separated by | or similar separators.
        if "|" in cleaned_line and not cleaned_line.lower().startswith(
            ("technologies:", "skills:")
        ):
            save_experience()

            current_experience = {
                "title": cleaned_line,
                "lines": []
            }

        elif current_experience:
            current_experience["lines"].append(cleaned_line)

        else:
            current_experience = {
                "title": cleaned_line,
                "lines": []
            }

    save_experience()

    return experience_details
