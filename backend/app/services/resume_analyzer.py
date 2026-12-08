
from backend.app.services.skill_extractor import extract_skills
from backend.app.services.education_extractor import extract_education
from backend.app.services.experience_extractor import extract_experience
from backend.app.services.project_extractor import extract_projects
from backend.app.services.resume_scorer import calculate_resume_score
from backend.app.services.resume_feedback import generate_resume_feedback


def analyze_resume_text(
    resume_text: str,
    target_role: str = "AI/ML Engineer"
) -> dict:
    """
    Analyze resume and extract skills, education,
    experience, projects, score, and role-based feedback.
    """

    if not isinstance(resume_text, str) or not resume_text.strip():
        raise ValueError("Resume text cannot be empty.")

    if not isinstance(target_role, str) or not target_role.strip():
        raise ValueError("Target role cannot be empty.")

    # Extract resume information
    skills = extract_skills(resume_text)
    education = extract_education(resume_text)
    experience = extract_experience(resume_text)
    projects = extract_projects(resume_text)

    total_skills = sum(
        len(skill_list)
        for skill_list in skills.values()
    )

    identified_categories = [
        category
        for category, skill_list in skills.items()
        if skill_list
    ]

    # Prepare analysis data
    analysis_data = {
        "target_role": target_role,
        "total_skills": total_skills,
        "identified_categories": identified_categories,
        "skills": skills,
        "education": education,
        "experience": experience,
        "projects": projects
    }

    # Calculate resume score
    score = calculate_resume_score(
        analysis_data,
        resume_text
    )

    analysis_data["resume_score"] = score

    # Generate resume feedback
    feedback = generate_resume_feedback(
        analysis_data,
        resume_text
    )

    analysis_data["feedback"] = feedback

    return analysis_data
