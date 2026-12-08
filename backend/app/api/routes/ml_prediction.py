
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.app.services.ml_prediction_api_service import (
    predict_candidate_performance
)


router = APIRouter()


# ==================================================
# REQUEST SCHEMA
# ==================================================

class PredictionRequest(BaseModel):

    target_role: str = Field(min_length=1)

    topic: str = Field(min_length=1)

    difficulty: str = Field(min_length=1)

    mode: str = Field(min_length=1)


# ==================================================
# PREDICTION API
# ==================================================

@router.post("/predict")
def predict_performance(request: PredictionRequest):

    result = predict_candidate_performance(
        target_role=request.target_role,
        topic=request.topic,
        difficulty=request.difficulty,
        mode=request.mode
    )

    if result["status"] == "model_not_available":

        raise HTTPException(
            status_code=503,
            detail=result["message"]
        )

    if result["status"] == "error":

        raise HTTPException(
            status_code=500,
            detail=result["message"]
        )

    return result
