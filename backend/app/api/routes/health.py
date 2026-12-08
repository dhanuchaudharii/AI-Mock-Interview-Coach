
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db

router = APIRouter()


# API health check
@router.get("/health")
def health_check():
    return {
        "status": "success",
        "message": "Mock Interview Coach API is running"
    }


# Database connection check
@router.get("/system")
def system_status(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        database_status = "Connected"
    except Exception:
        database_status = "Disconnected"

    return {
        "application": "AI Mock Interview Coach",
        "backend": "FastAPI",
        "database": database_status,
        "status": "Running"
    }
