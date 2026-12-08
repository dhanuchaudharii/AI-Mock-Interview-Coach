
import json

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.database.models import (
    InterviewSession,
    InterviewQuestion
)

from backend.app.services.ai_questions_generator import (
    generate_ai_questions
)

from backend.app.services.answer_evaluator import evaluate_answer

from backend.app.services.pdf_report_generator import (
    generate_interview_pdf
)


router = APIRouter()


# ==================================================
# REQUEST MODELS
# ==================================================

class InterviewCreateRequest(BaseModel):
    candidate_name: str = Field(min_length=1, max_length=100)
    target_role: str = Field(min_length=1, max_length=100)
    topic: str = Field(min_length=1, max_length=100)
    difficulty: str
    mode: str


class SubmitAnswerRequest(BaseModel):
    candidate_answer: str = Field(min_length=1, max_length=5000)


# ==================================================
# VALIDATION OPTIONS
# ==================================================

SUPPORTED_DIFFICULTIES = [
    "Beginner",
    "Intermediate",
    "Advanced"
]

SUPPORTED_MODES = [
    "Text-Based",
    "Voice-Based"
]


# ==================================================
# CREATE INTERVIEW SESSION
# ==================================================

@router.post("/sessions")
def create_interview_session(
    request: InterviewCreateRequest,
    db: Session = Depends(get_db)
):

    if not request.candidate_name.strip():
        raise HTTPException(400, "Candidate name cannot be empty.")

    if not request.target_role.strip() or not request.topic.strip():
        raise HTTPException(400, "Target role and topic cannot be empty.")

    if request.difficulty not in SUPPORTED_DIFFICULTIES:
        raise HTTPException(400, "Invalid interview difficulty.")

    if request.mode not in SUPPORTED_MODES:
        raise HTTPException(400, "Invalid interview mode.")

    try:
        new_session = InterviewSession(
            candidate_name=request.candidate_name.strip(),
            target_role=request.target_role.strip(),
            topic=request.topic.strip(),
            difficulty=request.difficulty,
            mode=request.mode,
            status="pending"
        )

        db.add(new_session)
        db.commit()
        db.refresh(new_session)

        return {
            "status": "success",
            "message": "Interview session created successfully.",
            "session": {
                "id": new_session.id,
                "candidate_name": new_session.candidate_name,
                "target_role": new_session.target_role,
                "topic": new_session.topic,
                "difficulty": new_session.difficulty,
                "mode": new_session.mode,
                "status": new_session.status,
                "total_score": new_session.total_score
            }
        }

    except Exception:
        db.rollback()
        raise HTTPException(500, "Unable to create interview session.")


# ==================================================
# GENERATE AI INTERVIEW QUESTIONS USING OLLAMA
# ==================================================

@router.post("/sessions/{session_id}/generate-questions")
def generate_questions(
    session_id: int,
    db: Session = Depends(get_db)
):

    session = db.query(InterviewSession).filter(
        InterviewSession.id == session_id
    ).first()

    if not session:
        raise HTTPException(404, "Interview session not found.")

    if session.status != "pending":
        raise HTTPException(
            400,
            "Interview session is not in pending status."
        )

    existing_questions = db.query(InterviewQuestion).filter(
        InterviewQuestion.session_id == session_id
    ).count()

    if existing_questions > 0:
        raise HTTPException(
            409,
            "Questions have already been generated for this session."
        )

    try:
        # Generate questions using Ollama
        generated_result = generate_ai_questions(
            target_role=session.target_role,
            topic=session.topic,
            difficulty=session.difficulty,
            number_of_questions=5
        )

        generated_questions = generated_result.get("questions")

        if not isinstance(generated_questions, list):
            raise ValueError("Invalid AI question response.")

        if len(generated_questions) != 5:
            raise ValueError("AI must generate exactly 5 questions.")

        saved_questions = []

        # Save questions into database
        for index, item in enumerate(generated_questions, start=1):

            if not isinstance(item, dict):
                raise ValueError("Invalid question returned by AI.")

            question_text = item.get("question")
            ideal_answer = item.get("ideal_answer")

            if (
                not isinstance(question_text, str)
                or not question_text.strip()
                or not isinstance(ideal_answer, str)
                or not ideal_answer.strip()
            ):
                raise ValueError("AI returned an invalid question or answer.")

            question = InterviewQuestion(
                session_id=session.id,
                question_number=index,
                question_text=question_text.strip(),
                ideal_answer=ideal_answer.strip()
            )

            db.add(question)
            saved_questions.append(question)

        session.status = "in_progress"

        db.commit()

        for question in saved_questions:
            db.refresh(question)

        return {
            "status": "success",
            "message": "AI interview questions generated successfully.",
            "generation_engine": "Ollama - Qwen 2.5 3B",
            "session_id": session.id,
            "total_questions": len(saved_questions),
            "questions": [
                {
                    "id": question.id,
                    "question_number": question.question_number,
                    "question_text": question.question_text,
                    "ideal_answer": question.ideal_answer
                }
                for question in saved_questions
            ]
        }

    except ValueError as error:
        db.rollback()
        raise HTTPException(400, str(error))

    except RuntimeError as error:
        db.rollback()
        raise HTTPException(503, str(error))

    except Exception as error:
        db.rollback()
        print("Interview question generation error:", str(error))

        raise HTTPException(
            500,
            "Unable to generate AI interview questions."
        )


# ==================================================
# SUBMIT AND EVALUATE CANDIDATE ANSWER
# ==================================================

@router.post("/sessions/{session_id}/questions/{question_id}/answer")
def submit_candidate_answer(
    session_id: int,
    question_id: int,
    request: SubmitAnswerRequest,
    db: Session = Depends(get_db)
):

    session = db.query(InterviewSession).filter(
        InterviewSession.id == session_id
    ).first()

    if not session:
        raise HTTPException(404, "Interview session not found.")

    question = db.query(InterviewQuestion).filter(
        InterviewQuestion.id == question_id,
        InterviewQuestion.session_id == session_id
    ).first()

    if not question:
        raise HTTPException(404, "Interview question not found.")

    candidate_answer = request.candidate_answer.strip()

    if not candidate_answer:
        raise HTTPException(400, "Candidate answer cannot be empty.")

    if session.status != "in_progress":
        raise HTTPException(400, "Interview session is not in progress.")

    if not question.ideal_answer:
        raise HTTPException(400, "Ideal answer is not available for evaluation.")

    try:
        evaluation = evaluate_answer(
            candidate_answer=candidate_answer,
            ideal_answer=question.ideal_answer
        )

        score = float(evaluation["score"])

        if not 0 <= score <= 10:
            raise ValueError("Evaluation score must be between 0 and 10.")

        question.candidate_answer = candidate_answer
        question.score = score
        question.feedback = json.dumps(evaluation)

        db.commit()
        db.refresh(question)

        return {
            "status": "success",
            "message": "Candidate answer evaluated successfully.",
            "session_id": session_id,
            "question": {
                "id": question.id,
                "question_number": question.question_number,
                "question_text": question.question_text,
                "candidate_answer": question.candidate_answer,
                "score": question.score,
                "evaluation": evaluation
            }
        }

    except ValueError as error:
        db.rollback()
        raise HTTPException(400, str(error))

    except Exception:
        db.rollback()
        raise HTTPException(500, "Unable to evaluate candidate answer.")


# ==================================================
# COMPLETE INTERVIEW SESSION
# ==================================================

@router.post("/sessions/{session_id}/complete")
def complete_interview_session(
    session_id: int,
    db: Session = Depends(get_db)
):

    session = db.query(InterviewSession).filter(
        InterviewSession.id == session_id
    ).first()

    if not session:
        raise HTTPException(404, "Interview session not found.")

    if session.status != "in_progress":
        raise HTTPException(400, "Interview session is not in progress.")

    questions = db.query(InterviewQuestion).filter(
        InterviewQuestion.session_id == session_id
    ).order_by(
        InterviewQuestion.question_number
    ).all()

    if not questions:
        raise HTTPException(
            400,
            "No questions found for this interview session."
        )

    unanswered_questions = [
        question.question_number
        for question in questions
        if not question.candidate_answer
        or not question.candidate_answer.strip()
    ]

    if unanswered_questions:
        raise HTTPException(
            400,
            detail={
                "message": "Please answer all questions before completing the interview.",
                "unanswered_questions": unanswered_questions
            }
        )

    unevaluated_questions = [
        question.question_number
        for question in questions
        if question.score is None
    ]

    if unevaluated_questions:
        raise HTTPException(
            400,
            detail={
                "message": "Please ensure all answers are evaluated before completing the interview.",
                "unevaluated_questions": unevaluated_questions
            }
        )

    invalid_score_questions = [
        question.question_number
        for question in questions
        if not 0 <= question.score <= 10
    ]

    if invalid_score_questions:
        raise HTTPException(
            400,
            detail={
                "message": "Some evaluation scores are invalid.",
                "invalid_score_questions": invalid_score_questions
            }
        )

    try:
        total_score = sum(
            question.score for question in questions
        )

        average_score = round(
            total_score / len(questions),
            2
        )

        session.total_score = average_score
        session.status = "completed"
        session.completed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(session)

        return {
            "status": "success",
            "message": "Interview session completed successfully.",
            "session": {
                "id": session.id,
                "candidate_name": session.candidate_name,
                "target_role": session.target_role,
                "topic": session.topic,
                "difficulty": session.difficulty,
                "total_questions": len(questions),
                "answered_questions": len(questions),
                "total_score": session.total_score,
                "maximum_score": 10,
                "status": session.status,
                "completed_at": session.completed_at
            }
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            500,
            "Unable to complete interview session."
        )


# ==================================================
# GET INTERVIEW HISTORY
# ==================================================

@router.get("/sessions")
def get_interview_history(
    db: Session = Depends(get_db)
):

    try:
        sessions = db.query(InterviewSession).order_by(
            InterviewSession.created_at.desc()
        ).all()

        history = []

        for session in sessions:
            history.append({
                "id": session.id,
                "candidate_name": session.candidate_name,
                "target_role": session.target_role,
                "topic": session.topic,
                "difficulty": session.difficulty,
                "mode": session.mode,
                "status": session.status,
                "total_score": session.total_score,
                "created_at": session.created_at,
                "completed_at": session.completed_at
            })

        return {
            "status": "success",
            "total_sessions": len(history),
            "sessions": history
        }

    except Exception:
        raise HTTPException(
            500,
            "Unable to retrieve interview history."
        )


# ==================================================
# GET INDIVIDUAL INTERVIEW REPORT
# ==================================================

@router.get("/sessions/{session_id}/report")
def get_interview_report(
    session_id: int,
    db: Session = Depends(get_db)
):

    session = db.query(InterviewSession).filter(
        InterviewSession.id == session_id
    ).first()

    if not session:
        raise HTTPException(
            404,
            "Interview session not found."
        )

    try:
        questions = db.query(InterviewQuestion).filter(
            InterviewQuestion.session_id == session_id
        ).order_by(
            InterviewQuestion.question_number
        ).all()

        question_reports = []

        for question in questions:

            evaluation = None

            if question.feedback:
                try:
                    evaluation = json.loads(question.feedback)
                except json.JSONDecodeError:
                    evaluation = None

            question_reports.append({
                "question_id": question.id,
                "question_number": question.question_number,
                "question_text": question.question_text,
                "ideal_answer": question.ideal_answer,
                "candidate_answer": question.candidate_answer,
                "score": question.score,
                "maximum_score": 10,
                "evaluation": evaluation
            })

        return {
            "status": "success",
            "report": {
                "session_id": session.id,
                "candidate_name": session.candidate_name,
                "target_role": session.target_role,
                "topic": session.topic,
                "difficulty": session.difficulty,
                "mode": session.mode,
                "status": session.status,
                "total_questions": len(questions),
                "answered_questions": sum(
                    1 for question in questions
                    if question.candidate_answer
                ),
                "total_score": session.total_score,
                "maximum_score": 10,
                "created_at": session.created_at,
                "completed_at": session.completed_at,
                "questions": question_reports
            }
        }

    except Exception:
        raise HTTPException(
            500,
            "Unable to retrieve interview report."
        )


# ==================================================
# DOWNLOAD INTERVIEW REPORT AS PDF
# ==================================================

@router.get("/sessions/{session_id}/report/pdf")
def download_interview_report_pdf(
    session_id: int,
    db: Session = Depends(get_db)
):

    session = db.query(InterviewSession).filter(
        InterviewSession.id == session_id
    ).first()

    if not session:
        raise HTTPException(
            404,
            "Interview session not found."
        )

    if session.status != "completed":
        raise HTTPException(
            400,
            "PDF report is available only for completed interviews."
        )

    try:
        questions = db.query(InterviewQuestion).filter(
            InterviewQuestion.session_id == session_id
        ).order_by(
            InterviewQuestion.question_number
        ).all()

        question_reports = []

        for question in questions:

            evaluation = None

            if question.feedback:
                try:
                    evaluation = json.loads(question.feedback)
                except json.JSONDecodeError:
                    evaluation = None

            question_reports.append({
                "question_id": question.id,
                "question_number": question.question_number,
                "question_text": question.question_text,
                "ideal_answer": question.ideal_answer,
                "candidate_answer": question.candidate_answer,
                "score": question.score,
                "maximum_score": 10,
                "evaluation": evaluation
            })

        report_data = {
            "session_id": session.id,
            "candidate_name": session.candidate_name,
            "target_role": session.target_role,
            "topic": session.topic,
            "difficulty": session.difficulty,
            "mode": session.mode,
            "status": session.status,
            "total_questions": len(questions),
            "answered_questions": sum(
                1 for question in questions
                if question.candidate_answer
            ),
            "total_score": session.total_score,
            "maximum_score": 10,
            "created_at": session.created_at,
            "completed_at": session.completed_at,
            "questions": question_reports
        }

        pdf_buffer = generate_interview_pdf(report_data)

        filename = f"interview_report_{session.id}.pdf"

        return StreamingResponse(
            pdf_buffer,
            media_type="application/pdf",
            headers={
                "Content-Disposition": (
                    f'attachment; filename="{filename}"'
                )
            }
        )

    except Exception as error:
        db.rollback()
        print("PDF report generation error:", str(error))

        raise HTTPException(
            500,
            "Unable to generate PDF report."
        )
