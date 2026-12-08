
import os
import json
import requests

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GEMINI_MODEL = "gemini-3.5-flash-lite"

GEMINI_API_URL = (
    f"https://generativelanguage.googleapis.com/v1beta/"
    f"models/{GEMINI_MODEL}:generateContent"
)


def generate_ai_questions(
    target_role,
    topic,
    difficulty,
    number_of_questions=5
) -> dict:

    if not target_role or not topic or not difficulty:
        raise ValueError(
            "Target role, topic and difficulty are required."
        )

    if not 1 <= number_of_questions <= 10:
        raise ValueError(
            "Number of questions must be between 1 and 10."
        )

    if not GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is not configured."
        )

    prompt = f"""
You are an expert technical interviewer.

Generate exactly {number_of_questions} {difficulty} level
interview questions for the role of {target_role}
on the topic {topic}.

For every question, provide:
1. A clear interview question.
2. A technically correct and detailed ideal answer.

Return ONLY valid JSON in this format:

{{
    "questions": [
        {{
            "question": "Write the interview question here",
            "ideal_answer": "Write a clear ideal answer here"
        }}
    ]
}}

Do not include markdown or text outside JSON.
"""

    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": prompt
                    }
                ]
            }
        ],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.7
        }
    }

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": GEMINI_API_KEY
    }

    try:

        response = requests.post(
            GEMINI_API_URL,
            headers=headers,
            json=payload,
            timeout=60
        )

        response.raise_for_status()

        result = response.json()

        candidates = result.get("candidates", [])

        if not candidates:
            raise RuntimeError(
                "Gemini did not return any generated content."
            )

        parts = candidates[0].get(
            "content", {}
        ).get("parts", [])

        if not parts or not parts[0].get("text"):
            raise RuntimeError(
                "Gemini returned an empty response."
            )

        generated_text = parts[0]["text"]

        generated_data = json.loads(generated_text)

        questions = generated_data.get("questions")

        if not isinstance(questions, list):
            raise RuntimeError(
                "Invalid question format received from Gemini."
            )

        if len(questions) != number_of_questions:
            raise RuntimeError(
                "Gemini returned an unexpected number of questions."
            )

        for item in questions:

            if not isinstance(item, dict):
                raise RuntimeError(
                    "Invalid question object received."
                )

            question = item.get("question")
            ideal_answer = item.get("ideal_answer")

            if not isinstance(question, str) or not question.strip():
                raise RuntimeError(
                    "Question is missing or invalid."
                )

            if not isinstance(ideal_answer, str) or not ideal_answer.strip():
                raise RuntimeError(
                    "Ideal answer is missing or invalid."
                )

        return {
            "target_role": target_role,
            "topic": topic,
            "difficulty": difficulty,
            "questions": questions
        }

    except requests.exceptions.HTTPError as exc:
        raise RuntimeError(
            f"Gemini API HTTP error: {exc.response.status_code} - "
            f"{exc.response.text[:500]}"
        ) from exc

    except requests.exceptions.RequestException as exc:
        raise RuntimeError(
            f"Gemini API request failed: {exc}"
        ) from exc

    except json.JSONDecodeError as exc:
        raise RuntimeError(
            "Gemini returned invalid JSON."
        ) from exc
