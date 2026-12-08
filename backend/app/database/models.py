
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Text,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from backend.app.database.connection import Base


# ==================================================
# INTERVIEW SESSION MODEL
# ==================================================

class InterviewSession(Base):

    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)

    candidate_name = Column(String(100), nullable=False)

    target_role = Column(String(100), nullable=False)

    topic = Column(String(100), nullable=False)

    difficulty = Column(String(50), nullable=False)

    mode = Column(String(50), nullable=False)

    status = Column(
        String(30),
        default="pending",
        nullable=False
    )

    total_score = Column(Float, default=0.0)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    completed_at = Column(DateTime(timezone=True), nullable=True)

    # One session can contain multiple questions
    questions = relationship(
        "InterviewQuestion",
        back_populates="session",
        cascade="all, delete-orphan"
    )


# ==================================================
# INTERVIEW QUESTION MODEL
# ==================================================

class InterviewQuestion(Base):

    __tablename__ = "interview_questions"

    id = Column(Integer, primary_key=True, index=True)

    session_id = Column(
        Integer,
        ForeignKey("interview_sessions.id"),
        nullable=False
    )

    question_number = Column(Integer, nullable=False)

    question_text = Column(Text, nullable=False)

    candidate_answer = Column(Text, nullable=True)

    ideal_answer = Column(Text, nullable=True)

    score = Column(Float, default=0.0)

    feedback = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    # Connect question with its interview session
    session = relationship(
        "InterviewSession",
        back_populates="questions"
    )
