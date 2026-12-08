
import numpy as np
import pandas as pd

from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.app.database.models import (
    InterviewSession,
    InterviewQuestion
)


# ==================================================
# FETCH COMPLETED INTERVIEWS
# ==================================================

def get_completed_interviews(db: Session):

    sessions = db.query(InterviewSession).filter(
        InterviewSession.status == "completed"
    ).all()

    return sessions


# ==================================================
# PREPARE INTERVIEW DATA USING PANDAS
# ==================================================

def prepare_interview_dataframe(sessions):

    records = []

    for session in sessions:

        records.append({
            "session_id": session.id,
            "candidate_name": session.candidate_name,
            "target_role": session.target_role,
            "topic": session.topic,
            "difficulty": session.difficulty,
            "mode": session.mode,
            "total_score": session.total_score,
            "created_at": session.created_at,
            "completed_at": session.completed_at
        })

    columns = [
        "session_id",
        "candidate_name",
        "target_role",
        "topic",
        "difficulty",
        "mode",
        "total_score",
        "created_at",
        "completed_at"
    ]

    return pd.DataFrame(records, columns=columns)


# ==================================================
# GENERATE OVERALL ANALYTICS
# ==================================================

def generate_overall_analytics(db: Session):

    sessions = get_completed_interviews(db)

    df = prepare_interview_dataframe(sessions)

    if df.empty:

        return {
            "total_interviews": 0,
            "total_candidates": 0,
            "average_score": 0,
            "highest_score": 0,
            "lowest_score": 0,
            "score_distribution": {}
        }

    scores = np.array(
        df["total_score"].dropna().tolist(),
        dtype=float
    )

    return {
        "total_interviews": len(df),

        "total_candidates": int(
            df["candidate_name"].nunique()
        ),

        "average_score": round(
            float(np.mean(scores)), 2
        ) if len(scores) else 0,

        "highest_score": round(
            float(np.max(scores)), 2
        ) if len(scores) else 0,

        "lowest_score": round(
            float(np.min(scores)), 2
        ) if len(scores) else 0,

        "score_distribution": {
            "Beginner (0-4)": int(
                ((scores >= 0) & (scores < 4)).sum()
            ),

            "Intermediate (4-7)": int(
                ((scores >= 4) & (scores < 7)).sum()
            ),

            "Advanced (7-10)": int(
                ((scores >= 7) & (scores <= 10)).sum()
            )
        }
    }


# ==================================================
# ROLE-WISE PERFORMANCE ANALYSIS
# ==================================================

def generate_role_analytics(db: Session):

    sessions = get_completed_interviews(db)

    df = prepare_interview_dataframe(sessions)

    if df.empty:
        return []

    role_analysis = (
        df.groupby("target_role")["total_score"]
        .agg(["count", "mean", "max", "min"])
        .reset_index()
    )

    role_analysis = role_analysis.round(2)

    return role_analysis.to_dict(orient="records")


# ==================================================
# QUESTION-WISE PERFORMANCE ANALYSIS
# ==================================================

def generate_question_analytics(db: Session):

    results = (
        db.query(
            InterviewQuestion.question_number,
            func.avg(InterviewQuestion.score).label("average_score"),
            func.count(InterviewQuestion.id).label("total_answers")
        )
        .join(
            InterviewSession,
            InterviewSession.id == InterviewQuestion.session_id
        )
        .filter(
            InterviewSession.status == "completed",
            InterviewQuestion.score.isnot(None)
        )
        .group_by(InterviewQuestion.question_number)
        .order_by(InterviewQuestion.question_number)
        .all()
    )

    return [
        {
            "question_number": result.question_number,
            "average_score": round(float(result.average_score), 2),
            "total_answers": result.total_answers
        }
        for result in results
    ]


# ==================================================
# COMPLETE ANALYTICS RESPONSE
# ==================================================

def generate_analytics_dashboard(db: Session):

    return {
        "status": "success",
        "overall": generate_overall_analytics(db),
        "role_performance": generate_role_analytics(db),
        "question_performance": generate_question_analytics(db)
    }
