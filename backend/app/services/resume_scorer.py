
import re


# --------------------------------------------------
# ROLE-SPECIFIC TECHNICAL SKILL REQUIREMENTS
# --------------------------------------------------

ROLE_SKILLS = {
    "AI/ML Engineer": [
        "Python",
        "Machine Learning",
        "Deep Learning",
        "Scikit-learn",
        "TensorFlow",
        "PyTorch",
        "Pandas",
        "NumPy",
        "NLP",
        "LSTM",
        "Generative AI",
        "RAG",
        "LLMs",
        "Hugging Face",
        "FAISS"
    ],

    "Data Scientist": [
        "Python",
        "SQL",
        "Machine Learning",
        "Statistics",
        "Pandas",
        "NumPy",
        "Scikit-learn",
        "Data Visualization",
        "TensorFlow",
        "PyTorch",
        "Data Analysis",
        "Deep Learning"
    ],

    "Python Developer": [
        "Python",
        "OOP",
        "Data Structures",
        "Algorithms",
        "Flask",
        "Django",
        "FastAPI",
        "REST APIs",
        "SQL",
        "MySQL",
        "MongoDB",
        "Git"
    ],

    "Full Stack Developer": [
        "HTML5",
        "CSS3",
        "JavaScript",
        "React",
        "Python",
        "Flask",
        "FastAPI",
        "REST APIs",
        "SQL",
        "MySQL",
        "MongoDB",
        "Git"
    ],

    "Java Developer": [
        "Java",
        "OOP",
        "Data Structures",
        "Algorithms",
        "Spring Boot",
        "REST APIs",
        "SQL",
        "MySQL",
        "Hibernate",
        "Git"
    ]
}


# --------------------------------------------------
# ROLE-SPECIFIC CORE SKILL PRIORITIES
# --------------------------------------------------

ROLE_CORE_SKILLS = {
    "AI/ML Engineer": [
        "Python",
        "Machine Learning",
        "Deep Learning"
    ],

    "Data Scientist": [
        "Python",
        "SQL",
        "Machine Learning",
        "Statistics",
        "Data Analysis"
    ],

    "Python Developer": [
        "Python",
        "OOP",
        "Data Structures",
        "Algorithms"
    ],

    "Full Stack Developer": [
        "JavaScript",
        "React",
        "Python",
        "REST APIs"
    ],

    "Java Developer": [
        "Java",
        "OOP",
        "Data Structures",
        "Algorithms"
    ]
}


# --------------------------------------------------
# TECHNOLOGY NAME ALIASES
# --------------------------------------------------

SKILL_ALIASES = {
    "scikit-learn": [
        "scikit learn",
        "sklearn"
    ],

    "hugging face": [
        "huggingface",
        "hugging face transformers"
    ],

    "llms": [
        "llm",
        "large language models",
        "large language model"
    ],

    "generative ai": [
        "gen ai"
    ],

    "rest apis": [
        "rest api"
    ],

    "natural language processing": [
        "nlp"
    ],

    "nlp": [
        "natural language processing"
    ],

    "react": [
        "react.js",
        "reactjs"
    ],

    "langchain": [
        "lang chain"
    ],

    "faiss": [
        "facebook ai similarity search"
    ]
}


# --------------------------------------------------
# COMMON TEXT NORMALIZATION
# --------------------------------------------------

def normalize_text(value: str) -> str:
    """Normalize text for consistent phrase matching."""

    if not isinstance(value, str):
        return ""

    value = value.lower()
    value = re.sub(r"[^a-z0-9+#]+", " ", value)

    return " ".join(value.split())


# --------------------------------------------------
# SKILL EVIDENCE CLASSIFICATION
# --------------------------------------------------

def extract_resume_section(
    resume_text: str,
    section_names: list
) -> str:
    """Extract content from selected resume sections."""

    if not isinstance(resume_text, str):
        return ""

    known_headings = {
        "profile summary",
        "professional summary",
        "career objective",
        "objective",
        "technical skill",
        "technical skills",
        "skills",
        "core domain expertise",
        "projects",
        "education",
        "experience",
        "work experience",
        "professional experience",
        "internship",
        "internship experience",
        "employment history",
        "certification",
        "certifications",
        "professional certifications"
    }

    selected_sections = {
        normalize_text(name)
        for name in section_names
    }

    extracted_lines = []
    collecting = False

    for line in resume_text.splitlines():

        cleaned_heading = normalize_text(
            line.strip().strip(":")
        )

        if cleaned_heading in known_headings:

            collecting = (
                cleaned_heading in selected_sections
            )

            continue

        if collecting:
            extracted_lines.append(line)

    return "\n".join(extracted_lines)


def skill_exists_in_text(
    text: str,
    skill: str
) -> bool:
    """Match a complete skill name or its known aliases."""

    normalized_text = normalize_text(text)

    if not normalized_text or not isinstance(skill, str):
        return False

    variations = [skill]

    variations.extend(
        SKILL_ALIASES.get(skill.lower(), [])
    )

    for variation in variations:

        normalized_variation = normalize_text(variation)

        if not normalized_variation:
            continue

        pattern = (
            r"(?<![a-z0-9])"
            + re.escape(normalized_variation)
            + r"(?![a-z0-9])"
        )

        if re.search(pattern, normalized_text):
            return True

    return False


def classify_skill_evidence(
    required_skills: list,
    projects: list,
    experience: list,
    education: list,
    resume_text: str
) -> dict:
    """
    Classify where each required skill appears.

    Status:
    - demonstrated: found in project or experience evidence
    - listed_only: found only in technical skills
    - education_only: found only in education/certification
    - not_found: not found in the checked sources
    """

    technical_text = extract_resume_section(
        resume_text,
        [
            "technical skill",
            "technical skills",
            "skills",
            "core domain expertise"
        ]
    )

    certification_text = extract_resume_section(
        resume_text,
        [
            "certification",
            "certifications",
            "professional certifications"
        ]
    )

    # Education evidence
    education_parts = []

    for item in education:

        if not isinstance(item, dict):
            continue

        for value in item.values():

            if isinstance(value, str):
                education_parts.append(value)

            elif isinstance(value, list):
                education_parts.extend(
                    str(element)
                    for element in value
                )

    education_text = " ".join(education_parts)
    education_text += " " + certification_text

    # Project evidence
    project_parts = []

    for project in projects:

        if not isinstance(project, dict):
            continue

        for field in [
            "project_name",
            "description",
            "technologies",
            "raw_text"
        ]:

            value = project.get(field, "")

            if isinstance(value, str):
                project_parts.append(value)

            elif isinstance(value, list):
                project_parts.extend(
                    str(element)
                    for element in value
                )

    project_text = " ".join(project_parts)

    # Work and internship evidence
    experience_parts = []

    for item in experience:

        if not isinstance(item, dict):
            continue

        for field in [
            "details",
            "description",
            "raw_text"
        ]:

            value = item.get(field, "")

            if isinstance(value, str):
                experience_parts.append(value)

    experience_text = " ".join(experience_parts)

    evidence_results = []

    summary = {
        "demonstrated": 0,
        "listed_only": 0,
        "education_only": 0,
        "not_found": 0
    }

    for skill in required_skills:

        sources = []

        if skill_exists_in_text(
            technical_text,
            skill
        ):
            sources.append("technical_skills")

        if skill_exists_in_text(
            project_text,
            skill
        ):
            sources.append("projects")

        if skill_exists_in_text(
            experience_text,
            skill
        ):
            sources.append("experience")

        if skill_exists_in_text(
            education_text,
            skill
        ):
            sources.append("education_certifications")

        if (
            "projects" in sources
            or "experience" in sources
        ):
            status = "demonstrated"

        elif "technical_skills" in sources:
            status = "listed_only"

        elif "education_certifications" in sources:
            status = "education_only"

        else:
            status = "not_found"

        summary[status] += 1

        evidence_results.append({
            "skill": skill,
            "status": status,
            "sources": sources
        })

    return {
        "summary": summary,
        "skills": evidence_results
    }


# --------------------------------------------------
# PROJECT RELEVANCE ANALYSIS - WEIGHTED VERSION
# --------------------------------------------------

def calculate_project_relevance(
    projects: list,
    target_role: str
) -> dict:
    """
    Calculate weighted project relevance for a target role.

    Analyzes:
    1. Project name
    2. Project description
    3. Technology stack
    4. Role-specific core skill priorities

    Project relevance remains separate from resume score.
    """

    if not isinstance(projects, list):
        projects = []

    if target_role not in ROLE_SKILLS:
        return {
            "target_role": target_role or None,
            "overall_relevance_percentage": None,
            "matched_skills": [],
            "missing_recommended_skills": [],
            "projects": []
        }

    required_skills = ROLE_SKILLS[target_role]

    core_skills = {
        skill.lower()
        for skill in ROLE_CORE_SKILLS.get(target_role, [])
    }

    skill_weights = {
        skill: (
            2.5 if skill.lower() in core_skills else 1.0
        )
        for skill in required_skills
    }

    total_weight = sum(skill_weights.values())

    def get_skill_variations(skill):

        variations = [skill]

        variations.extend(
            SKILL_ALIASES.get(skill.lower(), [])
        )

        return [
            normalize_text(value)
            for value in variations
        ]

    def contains_phrase(text, phrase):

        if not text or not phrase:
            return False

        return bool(
            re.search(
                r"(?<![a-z0-9])"
                + re.escape(phrase)
                + r"(?![a-z0-9])",
                text
            )
        )

    project_results = []
    all_matched_skills = set()
    seen_projects = set()

    for project in projects:

        if not isinstance(project, dict):
            continue

        project_name = project.get(
            "project_name",
            "Untitled Project"
        )

        description = project.get("description", "")
        technologies = project.get("technologies", [])

        if not isinstance(project_name, str):
            project_name = "Untitled Project"

        if not isinstance(description, str):
            description = ""

        if not isinstance(technologies, list):
            technologies = []

        project_name = (
            project_name.strip() or "Untitled Project"
        )

        project_key = project_name.lower()

        if project_key in seen_projects:
            continue

        seen_projects.add(project_key)

        project_name_normalized = normalize_text(
            project_name
        )

        description_normalized = normalize_text(
            description
        )

        technology_text = " ".join(
            normalize_text(technology)
            for technology in technologies
            if isinstance(technology, str)
        )

        technology_text = normalize_text(technology_text)

        matched_skills = []
        missing_skills = []
        matched_weight = 0

        for skill in required_skills:

            variations = get_skill_variations(skill)

            technology_match = any(
                contains_phrase(technology_text, variation)
                for variation in variations
            )

            name_match = any(
                contains_phrase(
                    project_name_normalized,
                    variation
                )
                for variation in variations
            )

            description_match = any(
                contains_phrase(
                    description_normalized,
                    variation
                )
                for variation in variations
            )

            if (
                technology_match
                or name_match
                or description_match
            ):

                matched_skills.append(skill)
                all_matched_skills.add(skill)

                matched_weight += skill_weights[skill]

            else:
                missing_skills.append(skill)

        relevance_percentage = round(
            (matched_weight / total_weight) * 100,
            2
        ) if total_weight else 0

        project_results.append({
            "project_name": project_name,
            "matched_skills": matched_skills,
            "missing_recommended_skills": missing_skills,
            "matched_skill_count": len(matched_skills),
            "total_required_skills": len(required_skills),
            "relevance_percentage": relevance_percentage
        })

    overall_matched_weight = sum(
        skill_weights[skill]
        for skill in all_matched_skills
    )

    overall_percentage = round(
        (overall_matched_weight / total_weight) * 100,
        2
    ) if total_weight else 0

    overall_missing = [
        skill
        for skill in required_skills
        if skill not in all_matched_skills
    ]

    project_results.sort(
        key=lambda item: item["relevance_percentage"],
        reverse=True
    )

    for rank, project in enumerate(
        project_results,
        start=1
    ):
        project["rank"] = rank

    return {
        "target_role": target_role,
        "overall_relevance_percentage": overall_percentage,
        "matched_skills": [
            skill
            for skill in required_skills
            if skill in all_matched_skills
        ],
        "missing_recommended_skills": overall_missing,
        "projects": project_results
    }


# --------------------------------------------------
# MAIN RESUME SCORING FUNCTION
# --------------------------------------------------

def calculate_resume_score(
    analysis: dict,
    resume_text: str
) -> dict:
    """
    Calculate a profile-aware and role-aware resume score.

    This is a rule-based quality indicator,
    not an ATS hiring prediction.
    """

    if not isinstance(analysis, dict):
        raise ValueError("Analysis must be a dictionary.")

    if not isinstance(resume_text, str) or not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    skills = analysis.get("skills", {})
    education = analysis.get("education", [])
    experience = analysis.get("experience", [])
    projects = analysis.get("projects", [])

    target_role = analysis.get("target_role", "")

    if not isinstance(target_role, str):
        target_role = ""

    if not isinstance(skills, dict):
        skills = {}

    if not isinstance(education, list):
        education = []

    if not isinstance(experience, list):
        experience = []

    if not isinstance(projects, list):
        projects = []

    resume_lower = resume_text.lower()

    # --------------------------------------------------
    # 1. PROFILE DETECTION
    # --------------------------------------------------

    valid_experience = [
        item for item in experience
        if isinstance(item, dict)
        and item.get("details")
        and item.get("description")
    ]

    internship_keywords = [
        "intern",
        "internship",
        "summer intern",
        "industrial training",
        "student trainee"
    ]

    professional_experience = []

    for item in valid_experience:

        experience_text = " ".join(
            str(item.get(field, ""))
            for field in [
                "details",
                "description",
                "raw_text"
            ]
        ).lower()

        is_internship = any(
            keyword in experience_text
            for keyword in internship_keywords
        )

        if not is_internship:
            professional_experience.append(item)

    profile_type = (
        "experienced"
        if professional_experience
        else "fresher"
    )

    is_fresher = profile_type == "fresher"

    # --------------------------------------------------
    # 2. SCORING WEIGHTS
    # --------------------------------------------------

    if is_fresher:

        weights = {
            "skills": 25,
            "education": 15,
            "projects": 40,
            "experience": 0,
            "completeness": 20
        }

    else:

        weights = {
            "skills": 20,
            "education": 10,
            "projects": 25,
            "experience": 30,
            "completeness": 15
        }

    # --------------------------------------------------
    # 3. ROLE-BASED SKILLS SCORE
    # --------------------------------------------------

    unique_skills = set()

    for category, items in skills.items():

        if not isinstance(items, list):
            continue

        for skill in items:

            if isinstance(skill, str) and skill.strip():
                unique_skills.add(skill.strip().lower())

    generic_skills = {
        "artificial intelligence",
        "machine learning",
        "deep learning",
        "backend services",
        "api",
        "api development",
        "api testing",
        "relational database concepts"
    }

    meaningful_skills = unique_skills - generic_skills

    matched_skills = []
    missing_skills = []
    relevance_ratio = None

    required_skills = ROLE_SKILLS.get(target_role, [])

    if required_skills:

        matched_skills = [
            skill
            for skill in required_skills
            if skill.lower() in unique_skills
        ]

        missing_skills = [
            skill
            for skill in required_skills
            if skill.lower() not in unique_skills
        ]

        relevance_ratio = (
            len(matched_skills) / len(required_skills)
        )

        skills_score = (
            relevance_ratio * weights["skills"]
        )

    else:

        skill_count_score = min(
            len(meaningful_skills) / 20,
            1
        ) * 20

        populated_categories = sum(
            1
            for items in skills.values()
            if isinstance(items, list)
            and any(
                isinstance(item, str) and item.strip()
                for item in items
            )
        )

        category_score = min(
            populated_categories / 5,
            1
        ) * 5

        skills_score = min(
            skill_count_score + category_score,
            weights["skills"]
        )

    # --------------------------------------------------
    # 4. EDUCATION SCORE
    # --------------------------------------------------

    education_points = 0
    seen_education = set()

    for item in education:

        if not isinstance(item, dict):
            continue

        qualification = item.get("qualification", "")
        institution = item.get("institution_or_details", "")
        years = item.get("years", [])

        if not isinstance(qualification, str):
            continue

        if not isinstance(institution, str):
            continue

        record_key = (
            qualification.strip().lower(),
            institution.strip().lower()
        )

        if record_key in seen_education:
            continue

        seen_education.add(record_key)

        record_points = 0

        if qualification.strip():
            record_points += 1

        if len(institution.strip()) >= 15:
            record_points += 1

        valid_years = []

        if isinstance(years, list):

            for year in years:

                match = re.fullmatch(
                    r"(19\d{2}|20\d{2})",
                    str(year).strip()
                )

                if match:

                    year_value = int(match.group())

                    if 1950 <= year_value <= 2027:
                        valid_years.append(year_value)

        valid_years = sorted(set(valid_years))

        if len(valid_years) >= 1:
            record_points += 1

        education_points += record_points

    education_score = min(
        education_points / 9,
        1
    ) * weights["education"]

    # --------------------------------------------------
    # 5. PROJECT QUALITY SCORE
    # --------------------------------------------------

    valid_projects = []
    seen_projects = set()

    purpose_keywords = [
        "problem",
        "objective",
        "designed to",
        "aim",
        "solve",
        "solution",
        "automate",
        "monitor",
        "analyze",
        "classify",
        "detect",
        "predict",
        "forecast",
        "answer questions",
        "custom documents",
        "retrieve information"
    ]

    implementation_keywords = [
        "developed",
        "built",
        "implemented",
        "integrated",
        "designed",
        "created",
        "deployed",
        "trained",
        "processed",
        "connected",
        "tested",
        "configured"
    ]

    outcome_keywords = [
        "improved",
        "reduced",
        "increased",
        "achieved",
        "accuracy",
        "precision",
        "recall",
        "f1-score",
        "efficiency",
        "time saved",
        "lower latency",
        "higher performance"
    ]

    for project in projects:

        if not isinstance(project, dict):
            continue

        project_name = project.get("project_name", "")
        description = project.get("description", "")
        technologies = project.get("technologies", [])

        if not isinstance(project_name, str):
            continue

        project_name = project_name.strip()

        if not project_name:
            continue

        project_key = project_name.lower()

        if project_key in seen_projects:
            continue

        seen_projects.add(project_key)

        if not isinstance(description, str):
            description = ""

        description_lower = description.lower()
        description_words = description.split()

        project_points = 0

        # A. Project identification: 1 point
        project_points += 1

        # B. Description quality: maximum 2 points
        if len(description_words) >= 30:
            project_points += 2

        elif len(description_words) >= 15:
            project_points += 1

        # C. Project purpose: 2 points
        if any(
            keyword in description_lower
            for keyword in purpose_keywords
        ):
            project_points += 2

        # D. Implementation evidence: maximum 3 points
        implementation_matches = sum(
            1
            for keyword in implementation_keywords
            if keyword in description_lower
        )

        if implementation_matches >= 3:
            project_points += 3

        elif implementation_matches >= 2:
            project_points += 2

        elif implementation_matches >= 1:
            project_points += 1

        # E. Technology stack: maximum 2 points
        valid_technologies = set()

        if isinstance(technologies, list):

            valid_technologies = {
                tech.strip().lower()
                for tech in technologies
                if isinstance(tech, str) and tech.strip()
            }

        if len(valid_technologies) >= 3:
            project_points += 2

        elif valid_technologies:
            project_points += 1

        # F. Project outcome: maximum 2 points
        has_outcome = any(
            keyword in description_lower
            for keyword in outcome_keywords
        )

        has_measurable_result = bool(
            re.search(
                r"\b\d+(?:\.\d+)?\s*(?:%|percent|ms|seconds|minutes)\b",
                description_lower
            )
        )

        if has_outcome or has_measurable_result:
            project_points += 2

        valid_projects.append(project_points)

    total_project_points = sum(
        sorted(valid_projects, reverse=True)[:2]
    )

    projects_score = min(
        total_project_points / 24,
        1
    ) * weights["projects"]

    # --------------------------------------------------
    # 6. EXPERIENCE SCORE
    # --------------------------------------------------

    experience_score = 0

    if weights["experience"] > 0:

        experience_score = min(
            len(professional_experience) / 3,
            1
        ) * weights["experience"]

    # --------------------------------------------------
    # 7. RESUME COMPLETENESS SCORE
    # --------------------------------------------------

    completeness_checks = {}

    # Contact information
    email_found = bool(
        re.search(
            r"\b[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}\b",
            resume_text
        )
    )

    phone_found = bool(
        re.search(
            r"(?<!\d)(?:\+91[-\s]?)?[6-9]\d{9}(?!\d)",
            resume_text
        )
    )

    completeness_checks["contact"] = (
        email_found and phone_found
    )

    # Profile summary
    summary_match = re.search(
        r"profile summary|professional summary|career objective|objective",
        resume_lower
    )

    summary_found = False

    if summary_match:

        summary_text = resume_lower[
            summary_match.end():
        ]

        summary_text = re.split(
            r"\n\s*(?:technical skills?|skills|education|projects|"
            r"experience|certifications?)\s*\n",
            summary_text,
            maxsplit=1
        )[0]

        summary_found = len(summary_text.split()) >= 15

    completeness_checks["summary"] = summary_found

    # Technical skills
    skills_heading_found = bool(
        re.search(
            r"technical\s+skills?|core\s+skills|skills",
            resume_lower
        )
    )

    completeness_checks["skills"] = (
        skills_heading_found
        and bool(meaningful_skills)
    )

    # Education
    completeness_checks["education"] = any(
        isinstance(item, dict)
        and bool(item.get("qualification"))
        and bool(item.get("institution_or_details"))
        for item in education
    )

    # Projects
    completeness_checks["projects"] = any(
        isinstance(project, dict)
        and bool(project.get("project_name"))
        and isinstance(project.get("description"), str)
        and bool(project.get("description").strip())
        for project in projects
    )

    # Certifications
    certification_match = re.search(
        r"certifications?|professional certifications?",
        resume_lower
    )

    certification_found = False

    if certification_match:

        certification_text = resume_lower[
            certification_match.end():
        ]

        certification_text = re.split(
            r"\n\s*(?:education|projects|experience|technical skills?)\s*\n",
            certification_text,
            maxsplit=1
        )[0]

        certification_found = (
            len(certification_text.split()) >= 2
        )

    completeness_checks["certifications"] = certification_found

    completed_sections = sum(
        completeness_checks.values()
    )

    completeness_score = (
        completed_sections / len(completeness_checks)
    ) * weights["completeness"]

    # --------------------------------------------------
    # 8. FINAL SCORE
    # --------------------------------------------------

    total_score = (
        skills_score
        + education_score
        + projects_score
        + experience_score
        + completeness_score
    )

    total_score = round(
        min(total_score, 100),
        2
    )

    relevance_percentage = (
        round(relevance_ratio * 100, 2)
        if relevance_ratio is not None
        else None
    )

    # --------------------------------------------------
    # 9. PROJECT RELEVANCE
    # --------------------------------------------------

    project_relevance = calculate_project_relevance(
        projects,
        target_role
    )

    # --------------------------------------------------
    # 10. SKILL EVIDENCE CLASSIFICATION
    # --------------------------------------------------

    skill_evidence = classify_skill_evidence(
        required_skills=required_skills,
        projects=projects,
        experience=experience,
        education=education,
        resume_text=resume_text
    )

    # --------------------------------------------------
    # 11. FINAL RESPONSE
    # --------------------------------------------------

    return {
        "profile_type": profile_type,

        "total_score": total_score,

        "maximum_score": 100,

        "role_relevance": {
            "target_role": target_role or None,
            "matched_skills": matched_skills,
            "missing_recommended_skills": missing_skills,
            "relevance_percentage": relevance_percentage,
            "skill_evidence": skill_evidence
        },

        "project_relevance": project_relevance,

        "score_breakdown": {
            "skills": {
                "score": round(skills_score, 2),
                "maximum": weights["skills"]
            },

            "education": {
                "score": round(education_score, 2),
                "maximum": weights["education"]
            },

            "projects": {
                "score": round(projects_score, 2),
                "maximum": weights["projects"]
            },

            "experience": {
                "score": round(experience_score, 2),
                "maximum": weights["experience"]
            },

            "completeness": {
                "score": round(completeness_score, 2),
                "maximum": weights["completeness"]
            }
        }
    }
