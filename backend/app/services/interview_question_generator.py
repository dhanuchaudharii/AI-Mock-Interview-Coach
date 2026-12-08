
from backend.app.services.ai_questions_generator import generate_ai_questions


# ==================================================
# INTERVIEW QUESTION GENERATOR
# ==================================================

def generate_interview_questions(
    topic: str,
    difficulty: str,
    number_of_questions: int = 5,
    target_role: str = "AI/ML Engineer"
) -> list:

    # Validate inputs
    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("Topic cannot be empty.")

    if not isinstance(difficulty, str) or not difficulty.strip():
        raise ValueError("Difficulty cannot be empty.")

    if not isinstance(target_role, str) or not target_role.strip():
        raise ValueError("Target role cannot be empty.")

    if (
        not isinstance(number_of_questions, int)
        or isinstance(number_of_questions, bool)
        or number_of_questions < 1
    ):
        raise ValueError("Number of questions must be a positive integer.")

    # Generate questions using Ollama AI
    result = generate_ai_questions(
        target_role=target_role.strip(),
        topic=topic.strip(),
        difficulty=difficulty.strip(),
        number_of_questions=number_of_questions
    )

    # Extract question list
    questions = result.get("questions")

    if not isinstance(questions, list):
        raise ValueError("AI returned an invalid question list.")

    return questions
