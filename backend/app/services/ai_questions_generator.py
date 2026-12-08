
import json
import requests

OLLAMA_API_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:3b"


def generate_ai_questions(
    target_role,
    topic,
    difficulty,
    number_of_questions=5
) -> dict:

    if not target_role or not topic or not difficulty:
        raise ValueError("Target role, topic and difficulty are required.")

    if number_of_questions < 1:
        raise ValueError("Number of questions must be at least 1.")

    prompt = f"""
Generate exactly {number_of_questions} {difficulty} level interview
questions for the role of {target_role} on the topic {topic}.

Return ONLY valid JSON in this format:
{{
    "questions": [
        {{
            "question": "Write the interview question here",
            "ideal_answer": "Write a clear ideal answer here"
        }}
    ]
}}

Do not include markdown or any text outside JSON.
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
        generated_data = json.loads(result["response"])

        questions = generated_data.get("questions")

        if not isinstance(questions, list):
            raise RuntimeError("Invalid question format returned by Ollama.")

        if len(questions) != number_of_questions:
            raise RuntimeError(
                f"Ollama returned {len(questions)} questions instead of "
                f"{number_of_questions}."
            )

        for question in questions:
            if not isinstance(question, dict):
                raise RuntimeError("Invalid question object returned by Ollama.")

            if not isinstance(question.get("question"), str):
                raise RuntimeError("Question text is missing or invalid.")

            if not isinstance(question.get("ideal_answer"), str):
                raise RuntimeError("Ideal answer is missing or invalid.")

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
        raise RuntimeError("Ollama request timed out. Try again.") from exc

    except requests.exceptions.HTTPError as exc:
        details = exc.response.text if exc.response is not None else str(exc)
        raise RuntimeError(f"Ollama API error: {details}") from exc

    except (KeyError, json.JSONDecodeError) as exc:
        raise RuntimeError(
            "Ollama returned an invalid JSON response."
        ) from exc

    except requests.exceptions.RequestException as exc:
        raise RuntimeError(f"Ollama request failed: {exc}") from exc
