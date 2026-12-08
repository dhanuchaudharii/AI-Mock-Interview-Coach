
import re


EDUCATION_HEADINGS = {
    "EDUCATION",
    "ACADEMIC QUALIFICATIONS",
    "EDUCATIONAL QUALIFICATIONS",
    "ACADEMIC BACKGROUND",
    "EDUCATION DETAILS"
}


STOP_HEADINGS = {
    "EXPERIENCE",
    "WORK EXPERIENCE",
    "PROFESSIONAL EXPERIENCE",
    "INTERNSHIP",
    "INTERNSHIP EXPERIENCE",
    "PROJECTS",
    "ACADEMIC PROJECTS",
    "PERSONAL PROJECTS",
    "TECHNICAL SKILLS",
    "TECHNICAL SKILL",
    "SKILLS",
    "CERTIFICATION",
    "CERTIFICATIONS",
    "ACHIEVEMENTS",
    "CORE DOMAIN EXPERTISE",
    "DECLARATION"
}


QUALIFICATIONS = [
    ("B.E.", r"\bB\.?\s*E\.?\b"),
    ("B.Tech", r"\bB\.?\s*Tech\.?\b"),
    ("B.Sc.", r"\bB\.?\s*Sc\.?\b"),
    ("M.E.", r"\bM\.?\s*E\.?\b"),
    ("M.Tech", r"\bM\.?\s*Tech\.?\b"),
    ("M.Sc.", r"\bM\.?\s*Sc\.?\b"),
    ("Diploma", r"\bDiploma\b"),
    ("HSC", r"\bHSC\b|\b12\s*th\b"),
    ("SSC", r"\bSSC\b|\b10\s*th\b"),
    ("Bachelor", r"\bBachelor(?:'s)?\b"),
    ("Master", r"\bMaster(?:'s)?\b")
]


def extract_education(resume_text: str) -> list:
    """
    Extract education records only from the Education section.
    """

    if not isinstance(resume_text, str) or not resume_text.strip():
        return []

    education_details = []
    education_section = False

    for original_line in resume_text.splitlines():

        line = re.sub(r"\s+", " ", original_line).strip()

        if not line:
            continue

        heading = line.strip(" :").upper()

        if heading in EDUCATION_HEADINGS:
            education_section = True
            continue

        if heading in STOP_HEADINGS:
            education_section = False
            continue

        if not education_section:
            continue

        cleaned_line = re.sub(
            r"^[•●▪\-*]\s*",
            "",
            line
        ).strip()

        qualification = None

        for name, pattern in QUALIFICATIONS:
            if re.search(pattern, cleaned_line, re.IGNORECASE):
                qualification = name
                break

        if not qualification:
            continue

        years = re.findall(
            r"\b(?:19|20)\d{2}\b",
            cleaned_line
        )

        education_details.append({
            "qualification": qualification,
            "institution_or_details": cleaned_line,
            "years": years,
            "raw_text": cleaned_line
        })

    return education_details
