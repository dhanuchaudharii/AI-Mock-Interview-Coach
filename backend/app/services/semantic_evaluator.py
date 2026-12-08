
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


# Load the embedding model
MODEL = SentenceTransformer("all-MiniLM-L6-v2")


def calculate_semantic_similarity(
    candidate_answer: str,
    ideal_answer: str
) -> float:

    if not candidate_answer or not candidate_answer.strip():
        raise ValueError("Candidate answer cannot be empty.")

    if not ideal_answer or not ideal_answer.strip():
        raise ValueError("Ideal answer cannot be empty.")

    # Convert both answers into embeddings
    embeddings = MODEL.encode([
        candidate_answer,
        ideal_answer
    ])

    # Calculate cosine similarity
    similarity = cosine_similarity(
        [embeddings[0]],
        [embeddings[1]]
    )[0][0]

    # Convert similarity into percentage
    return round(float(similarity) * 100, 2)
