
from functools import lru_cache
from sklearn.metrics.pairwise import cosine_similarity


@lru_cache(maxsize=1)
def get_embedding_model():
    """
    Load the Sentence Transformer model only when required.
    Cache it so it loads only once per process.
    """
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer("all-MiniLM-L6-v2")


def calculate_semantic_similarity(
    candidate_answer: str,
    ideal_answer: str
) -> float:

    if not candidate_answer or not candidate_answer.strip():
        raise ValueError("Candidate answer cannot be empty.")

    if not ideal_answer or not ideal_answer.strip():
        raise ValueError("Ideal answer cannot be empty.")

    model = get_embedding_model()

    embeddings = model.encode([
        candidate_answer,
        ideal_answer
    ])

    similarity = cosine_similarity(
        [embeddings[0]],
        [embeddings[1]]
    )[0][0]

    return round(float(similarity) * 100, 2)
