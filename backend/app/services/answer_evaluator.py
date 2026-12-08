
import re

from backend.app.services.semantic_evaluator import (
    calculate_semantic_similarity
)


# ==================================================
# STOP WORDS
# ==================================================

STOP_WORDS = {
    "the", "is", "are", "was", "were",
    "a", "an", "and", "or", "of", "to",
    "in", "on", "for", "with", "by",
    "it", "this", "that", "these", "those",
    "can", "could", "should", "would",
    "what", "which", "when", "where",
    "how", "why", "from", "as", "at",
    "be", "been", "being", "has", "have",
    "had", "do", "does", "did", "while",
    "whereas", "its", "their", "they",
    "them", "than", "then", "also"
}


# ==================================================
# TEXT NORMALIZATION
# ==================================================

def normalize_text(text: str) -> str:

    if not isinstance(text, str):
        return ""

    text = text.lower()

    text = re.sub(r"[^a-z0-9+#\s]", " ", text)

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ==================================================
# WORD NORMALIZATION
# ==================================================

def normalize_word(word: str) -> str:

    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"

    if word.endswith("ing") and len(word) > 5:
        word = word[:-3]

    elif word.endswith("ed") and len(word) > 4:
        word = word[:-2]

    elif word.endswith("es") and len(word) > 4:
        word = word[:-2]

    elif word.endswith("s") and len(word) > 3:
        word = word[:-1]

    return word


# ==================================================
# KEYWORD EXTRACTION
# ==================================================

def extract_keywords(text: str) -> set:

    normalized_text = normalize_text(text)

    words = normalized_text.split()

    keywords = {
        normalize_word(word)
        for word in words
        if word not in STOP_WORDS and len(word) > 1
    }

    return keywords


# ==================================================
# ANSWER EVALUATION
# ==================================================

def evaluate_answer(
    candidate_answer: str,
    ideal_answer: str
) -> dict:

    if not isinstance(candidate_answer, str) or not candidate_answer.strip():
        raise ValueError("Candidate answer cannot be empty.")

    if not isinstance(ideal_answer, str) or not ideal_answer.strip():
        raise ValueError("Ideal answer cannot be empty.")

    # Extract keywords
    candidate_keywords = extract_keywords(candidate_answer)
    ideal_keywords = extract_keywords(ideal_answer)

    if not ideal_keywords:
        raise ValueError("Ideal answer has no meaningful keywords.")

    # ==================================================
    # KEYWORD COVERAGE
    # ==================================================

    matched_keywords = candidate_keywords.intersection(
        ideal_keywords
    )

    missing_keywords = ideal_keywords.difference(
        candidate_keywords
    )

    keyword_coverage = (
        len(matched_keywords) / len(ideal_keywords)
    ) * 100

    # ==================================================
    # SEMANTIC SIMILARITY
    # ==================================================

    semantic_similarity = calculate_semantic_similarity(
        candidate_answer,
        ideal_answer
    )

    # ==================================================
    # ANSWER LENGTH
    # ==================================================

    candidate_word_count = len(candidate_answer.split())

    if candidate_word_count >= 20:
        length_factor = 1.0

    elif candidate_word_count >= 10:
        length_factor = 0.85

    else:
        length_factor = 0.65

    # ==================================================
    # FINAL SCORE
    # ==================================================

    # Keyword coverage: 40%
    # Semantic similarity: 60%

    combined_score = (
        (keyword_coverage * 0.40)
        +
        (semantic_similarity * 0.60)
    )

    score = (
        combined_score / 100
    ) * 10 * length_factor

    score = round(max(0, min(score, 10)), 2)

    # ==================================================
    # STRENGTHS
    # ==================================================

    strengths = []

    if keyword_coverage >= 70:
        strengths.append(
            "Good coverage of important technical concepts."
        )

    if semantic_similarity >= 70:
        strengths.append(
            "Answer is semantically similar to the expected answer."
        )

    if candidate_word_count >= 20:
        strengths.append(
            "Answer contains sufficient explanation."
        )

    if matched_keywords:
        strengths.append(
            "Relevant technical keywords are included."
        )

    # ==================================================
    # MISSING CONCEPTS
    # ==================================================

    missing_concepts = sorted(missing_keywords)

    # ==================================================
    # SUGGESTIONS
    # ==================================================

    suggestions = []

    if keyword_coverage < 70:
        suggestions.append(
            "Include more important technical concepts."
        )

    if semantic_similarity < 60:
        suggestions.append(
            "Improve the explanation so that it addresses the expected concept."
        )

    if candidate_word_count < 20:
        suggestions.append(
            "Provide a more detailed explanation."
        )

    if missing_concepts:
        suggestions.append(
            "Review the missing concepts and include them in your explanation."
        )

    if not suggestions:
        suggestions.append(
            "Maintain this answer quality and include practical examples."
        )

    # ==================================================
    # FINAL FEEDBACK
    # ==================================================

    if score >= 8:
        feedback = "Excellent answer."

    elif score >= 6:
        feedback = "Good answer, but some improvements are needed."

    elif score >= 4:
        feedback = "Average answer. Improve technical explanation."

    else:
        feedback = "Weak answer. Review the fundamental concepts."

    # ==================================================
    # RETURN RESULT
    # ==================================================

    return {
        "score": score,
        "maximum_score": 10,
        "keyword_coverage": round(keyword_coverage, 2),
        "semantic_similarity": semantic_similarity,
        "matched_keywords": sorted(matched_keywords),
        "missing_concepts": missing_concepts,
        "strengths": strengths,
        "suggestions": suggestions,
        "feedback": feedback
    }
