
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db

from backend.app.services.analytics_service import (
    generate_analytics_dashboard
)


router = APIRouter()


# ==================================================
# GET OVERALL INTERVIEW ANALYTICS
# ==================================================

@router.get("/")
def get_analytics_dashboard(
    db: Session = Depends(get_db)
):

    try:
        analytics = generate_analytics_dashboard(db)

        return analytics

    except Exception as error:

        print("Analytics API Error:", str(error))

        raise HTTPException(
            status_code=500,
            detail="Unable to generate interview analytics."
        )
