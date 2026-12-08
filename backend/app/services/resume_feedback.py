
import re


def generate_resume_feedback(analysis: dict, resume_text: str) -> dict:
    """
    Generate actionable, role-aware resume feedback.
    Uses rule-based checks and project relevance analysis.
    This is a quality assessment, not an ATS hiring prediction.
    """

    if not isinstance(analysis, dict):
        raise ValueError("Analysis must be a dictionary.")

    if not isinstance(resume_text, str):
        raise ValueError("Resume text must be a string.")

    if not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    resume_lower = resume_text.lower()

    skills = analysis.get("skills", {})
    education = analysis.get("education", [])
    experience = analysis.get("experience", [])
    projects = analysis.get("projects", [])
    target_role = analysis.get("target_role", "your target role")

    if not isinstance(skills, dict):
        skills = {}

    if not isinstance(education, list):
        education = []

    if not isinstance(experience, list):
        experience = []

    if not isinstance(projects, list):
        projects = []

    if not isinstance(target_role, str) or not target_role.strip():
        target_role = "your target role"

    strengths = []
    missing_sections = []
    suggestions = []

    # 1. Profile Detection

    score_data = analysis.get("resume_score", {})

    if isinstance(score_data, dict):
        profile_type = score_data.get("profile_type", "")
    else:
        profile_type = ""

    if profile_type not in ["fresher", "experienced"]:
        fresher_pattern = (
            r"\bfresher\b|"
            r"\bentry[- ]level\b|"
            r"\brecent graduate\b|"
            r"\bnew graduate\b"
        )

        profile_type = (
            "fresher"
            if re.search(fresher_pattern, resume_lower)
            else "experienced"
        )

    # 2. Skills Feedback

    all_skills = []

    for category, items in skills.items():
        if not isinstance(items, list):
            continue

        for skill in items:
            if isinstance(skill, str) and skill.strip():
                all_skills.append(skill.strip())

    normalized_skills = [
        skill.lower() for skill in all_skills
    ]

    unique_skills = set(normalized_skills)
    total_skills = len(unique_skills)

    if total_skills >= 10:
        strengths.append("Good technical skill coverage.")

    elif total_skills > 0:
        suggestions.append(
            "Add more relevant technical skills based on your target job role."
        )

    else:
        missing_sections.append("Technical Skills")

    if len(normalized_skills) > len(unique_skills):
        suggestions.append(
            "Remove duplicate skills from different categories."
        )

    if total_skills > 35:
        suggestions.append(
            "Prioritize the most relevant skills for your target job role "
            "instead of listing too many technologies."
        )

    # 3. Education Feedback

    valid_education = [
        item for item in education
        if isinstance(item, dict)
        and item.get("qualification")
        and item.get("institution_or_details")
    ]

    if valid_education:
        strengths.append("Education details are available.")
    else:
        missing_sections.append("Education")

    # 4. Experience Feedback

    valid_experience = [
        item for item in experience
        if isinstance(item, dict)
        and (
            item.get("details")
            or item.get("description")
        )
    ]

    if valid_experience:
        strengths.append(
            "Work or internship experience is included."
        )

    elif profile_type == "fresher":
        suggestions.append(
            "As a fresher, highlight internships, technical training, "
            "academic work, or practical experience where applicable."
        )

    else:
        suggestions.append(
            "Add relevant work experience with job responsibilities, "
            "contributions, and achievements where applicable."
        )

    # 5. Project Quality Feedback

    valid_projects = [
        project for project in projects
        if isinstance(project, dict)
        and project.get("project_name")
    ]

    if valid_projects:

        strengths.append(
            f"{len(valid_projects)} project(s) identified in the resume."
        )

        for project in valid_projects:

            project_name = str(
                project.get("project_name", "Unnamed Project")
            ).strip()

            description = project.get("description", "")

            if not isinstance(description, str):
                description = ""

            description_lower = description.lower()
            description_words = description.split()

            technologies = project.get("technologies", [])

            # Check 1: Description quality

            if len(description_words) < 20:
                suggestions.append(
                    f"'{project_name}': Expand the project description "
                    "with more implementation details."
                )

            # Check 2: Project purpose

            purpose_keywords = [
                "problem", "challenge", "purpose",
                "designed to", "aim", "objective",
                "solve", "solution", "automate",
                "monitor", "analyze", "classify",
                "detect", "predict", "forecast",
                "stock prices", "market trends",
                "question answering", "answer questions",
                "custom documents", "retrieve",
                "information retrieval"
            ]

            if not any(
                keyword in description_lower
                for keyword in purpose_keywords
            ):
                suggestions.append(
                    f"'{project_name}': Clearly explain the problem "
                    "your project solves or its main objective."
                )

            # Check 3: Implementation details

            implementation_keywords = [
                "developed", "built", "implemented",
                "integrated", "designed", "created",
                "deployed", "trained", "processed",
                "connected", "tested"
            ]

            if not any(
                keyword in description_lower
                for keyword in implementation_keywords
            ):
                suggestions.append(
                    f"'{project_name}': Explain your actual "
                    "technical implementation and contribution."
                )

            # Check 4: Technology stack

            valid_technologies = []

            if isinstance(technologies, list):
                valid_technologies = [
                    tech for tech in technologies
                    if isinstance(tech, str) and tech.strip()
                ]

            if not valid_technologies:
                suggestions.append(
                    f"'{project_name}': Add the technologies "
                    "and tools used in the project."
                )

            # Check 5: Project outcome

            outcome_keywords = [
                "accuracy", "performance", "reduced",
                "improved", "increased", "achieved",
                "result", "successfully", "efficiency",
                "prediction", "forecast"
            ]

            has_numeric_result = bool(
                re.search(
                    r"\b\d+(?:\.\d+)?\s*%?\b",
                    description
                )
            )

            has_outcome = (
                any(
                    keyword in description_lower
                    for keyword in outcome_keywords
                )
                or has_numeric_result
            )

            if not has_outcome:
                suggestions.append(
                    f"'{project_name}': Add actual project outcomes "
                    "or measurable results, if available. Do not invent metrics."
                )

    else:
        missing_sections.append("Projects")

    # 6. Project Relevance Feedback

    project_relevance = None

    if isinstance(score_data, dict):
        project_relevance = score_data.get("project_relevance")

    # Also support project_relevance at the top-level analysis dictionary.
    if not isinstance(project_relevance, dict):
        project_relevance = analysis.get("project_relevance")

    if isinstance(project_relevance, dict):

        overall_relevance = project_relevance.get(
            "overall_relevance_percentage"
        )

        matched_role_skills = project_relevance.get(
            "matched_skills", []
        )

        missing_role_skills = project_relevance.get(
            "missing_recommended_skills", []
        )

        project_relevance_details = project_relevance.get(
            "projects", []
        )

        if isinstance(overall_relevance, (int, float)):

            if overall_relevance >= 70:
                strengths.append(
                    f"Good project relevance for {target_role} "
                    f"({overall_relevance:.2f}%)."
                )

            elif overall_relevance >= 40:
                suggestions.append(
                    f"Improve project relevance for {target_role}. "
                    f"Current project relevance is {overall_relevance:.2f}%. "
                    "Highlight relevant technologies and implementation "
                    "details in your actual projects."
                )

            else:
                suggestions.append(
                    f"Your projects currently show limited keyword relevance "
                    f"to {target_role} ({overall_relevance:.2f}%). "
                    "Consider developing or improving projects that demonstrate "
                    "the technical requirements of this role."
                )

        if isinstance(matched_role_skills, list) and matched_role_skills:
            matched_count = len(matched_role_skills)

            strengths.append(
                f"Your projects demonstrate {matched_count} "
                f"recommended technical skill(s) for {target_role}."
            )

        if isinstance(missing_role_skills, list) and missing_role_skills:

            valid_missing_skills = [
                skill for skill in missing_role_skills
                if isinstance(skill, str) and skill.strip()
            ]

            if valid_missing_skills:
                displayed_skills = ", ".join(valid_missing_skills[:8])

                suggestions.append(
                    f"Your projects do not currently demonstrate these "
                    f"recommended {target_role} skills: {displayed_skills}. "
                    "If you have genuinely used these technologies, "
                    "highlight them in the relevant project descriptions. "
                    "Otherwise, consider learning and applying them in a "
                    "suitable project."
                )

        # Project-wise relevance feedback

        if isinstance(project_relevance_details, list):

            for project_detail in project_relevance_details:

                if not isinstance(project_detail, dict):
                    continue

                project_name = project_detail.get(
                    "project_name",
                    "Unnamed Project"
                )

                relevance = project_detail.get(
                    "relevance_percentage"
                )

                if relevance is None:
                    relevance = project_detail.get(
                        "relevance"
                    )

                if not isinstance(relevance, (int, float)):
                    continue

                if relevance < 40:
                    suggestions.append(
                        f"'{project_name}': This project has relatively "
                        f"low relevance ({relevance:.2f}%) to {target_role}. "
                        "Explain its relevant technical contribution more "
                        "clearly, where applicable."
                    )

                elif relevance >= 70:
                    strengths.append(
                        f"'{project_name}' is strongly aligned with "
                        f"{target_role} ({relevance:.2f}%)."
                    )

    # 7. Profile Summary Feedback

    summary_patterns = [
        "profile summary",
        "professional summary",
        "career objective",
        "objective"
    ]

    summary_found = any(
        heading in resume_lower
        for heading in summary_patterns
    )

    if not summary_found:
        missing_sections.append("Profile Summary")

    else:
        summary_match = re.search(
            r"profile summary|professional summary|career objective|objective",
            resume_lower
        )

        summary_text = resume_lower[summary_match.end():]

        summary_text = re.split(
            r"\n\s*(?:technical skills?|education|projects|"
            r"experience|certifications?)\s*\n",
            summary_text,
            maxsplit=1
        )[0]

        if len(summary_text.split()) < 15:
            suggestions.append(
                "Expand your profile summary to explain your "
                "technical background, key skills, and career objective."
            )

    # 8. Certification Feedback

    certification_pattern = re.search(
        r"certifications?|professional certifications?",
        resume_lower
    )

    if not certification_pattern:
        suggestions.append(
            "Add relevant certifications or technical training "
            "if you have completed any."
        )

    # 9. Contact Information Feedback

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

    if not email_found:
        suggestions.append(
            "Add a valid professional email address."
        )

    if not phone_found:
        suggestions.append(
            "Add a valid contact phone number."
        )

    # 10. General Resume Feedback

    if len(resume_text.split()) < 100:
        suggestions.append(
            "Resume content appears short. Add relevant details "
            "about your skills, education, and projects."
        )

    if not strengths:
        strengths.append(
            "Resume analysis completed. More relevant information "
            "is needed to identify strong sections."
        )

    if not suggestions and not missing_sections:
        suggestions.append(
            "Your resume covers the main sections. Keep it updated "
            "with relevant skills and genuine achievements."
        )

    # 11. Remove Duplicate Feedback Messages

    strengths = list(dict.fromkeys(strengths))
    missing_sections = list(dict.fromkeys(missing_sections))
    suggestions = list(dict.fromkeys(suggestions))

    # 12. Final Feedback

    return {
        "strengths": strengths,
        "missing_sections": missing_sections,
        "suggestions": suggestions
    }
