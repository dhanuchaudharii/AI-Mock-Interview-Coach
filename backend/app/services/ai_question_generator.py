
import requests


OLLAMA_API_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:3b"


def generate_ai_questions(
    target_role: str,
    topic: str,
    difficulty: str,
    number_of_questions: int = 5
) -> dict:

    if not target_role.strip():
        raise ValueError("Target role cannot be empty.")

    if not topic.strip():
        raise ValueError("Topic cannot be empty.")

    if not difficulty.strip():
        raise ValueError("Difficulty cannot be empty.")

    if not 1 <= number_of_questions <= 10:
        raise ValueError("Number of questions must be between 1 and 10.")

    prompt = f"""
You are an expert technical interviewer.

Generate exactly {number_of_questions} interview questions.

Target Role: {target_role}
Topic: {topic}
Difficulty: {difficulty}

For each question, provide:
1. A clear interview question.
2. A technically correct ideal answer.

Return ONLY valid JSON in this format:

{{
    "questions": [
        {{
            "question": "Question text",
            "ideal_answer": "Ideal answer"
        }}
    ]
}}

Do not include Markdown or explanations outside JSON.
"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "format": "json"
    }

    try:
        response = requests.post(
            OLLAMA_API_URL,
            json=payload,
            timeout=180
        )

        response.raise_for_status()

        result = response.json()

        import json

        generated_data = json.loads(result["response"])

        questions = generated_data.get("questions")

        if not isinstance(questions, list):
            raise ValueError("Invalid question format returned by AI.")

        if len(questions) != number_of_questions:
            raise ValueError("AI did not generate the requested number of questions.")

        for question in questions:
            if (
                not isinstance(question, dict)
                or not isinstance(question.get("question"), str)
                or not question["question"].strip()
                or not isinstance(question.get("ideal_answer"), str)
                or not question["ideal_answer"].strip()
            ):
                raise ValueError("AI returned an invalid question or ideal answer.")

        return {
            "target_role": target_role,
            "topic": topic,
            "difficulty": difficulty,
            "total_questions": len(questions),
            "questions": questions
        }

    except requests.exceptions.ConnectionError as exc:
        raise RuntimeError(
            "Cannot connect to Ollama. Make sure Ollama is running."
        ) from exc

    except requests.exceptions.Timeout as exc:
        raise RuntimeError(
            "Ollama request timed out. Try again."
        ) from exc

    except requests.exceptions.RequestException as exc:
        raise RuntimeError(
            f"Ollama API error: {exc}"
        ) from exc
