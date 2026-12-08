
import numpy as np
import pandas as pd

from sqlalchemy.orm import Session

from backend.app.database.models import (
    InterviewSession,
    InterviewQuestion
)


# ==================================================
# FETCH COMPLETED INTERVIEWS
# ==================================================

def get_ml_training_data(db: Session):

    sessions = db.query(InterviewSession).filter(
        InterviewSession.status == "completed"
    ).all()

    return sessions


# ==================================================
# PREPARE ML DATASET
# ==================================================

def prepare_ml_dataset(sessions):

    records = []

    for session in sessions:

        questions = session.questions

        scores = [
            question.score
            for question in questions
            if question.score is not None
        ]

        scores = np.array(scores, dtype=float)

        records.append({

            "target_role": session.target_role,

            "topic": session.topic,

            "difficulty": session.difficulty,

            "mode": session.mode,

            "total_score": session.total_score,

            "average_question_score": (
                float(np.mean(scores))
                if len(scores) else 0
            ),

            "minimum_question_score": (
                float(np.min(scores))
                if len(scores) else 0
            ),

            "maximum_question_score": (
                float(np.max(scores))
                if len(scores) else 0
            ),

            "total_questions": len(questions),

            "answered_questions": sum(
                1 for question in questions
                if question.candidate_answer
                and question.candidate_answer.strip()
            )

        })

    return pd.DataFrame(records)


# ==================================================
# PREPARE FEATURES (X) AND TARGET (Y)
# ==================================================

def get_ml_features_and_target(db: Session):

    sessions = get_ml_training_data(db)

    df = prepare_ml_dataset(sessions)

    if df.empty:
        return None, None, df

    # Remove records with invalid target scores
    df = df.dropna(subset=["total_score"])

    if df.empty:
        return None, None, df

    # Input features available before interview
    X = df[
        [
            "target_role",
            "topic",
            "difficulty",
            "mode"
        ]
    ].copy()

    # Prediction target
    y = df["total_score"].astype(float)

    return X, y, df
