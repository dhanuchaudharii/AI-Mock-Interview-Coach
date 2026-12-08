
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db

from backend.app.services.ml_prediction_service import (
    get_ml_features_and_target
)

from backend.app.services.ml_model_training import (
    train_ml_models
)

from backend.app.services.ml_model_storage import (
    save_ml_model
)


router = APIRouter()


# ==================================================
# ML MODEL TRAINING API
# ==================================================

@router.post("/train")
def train_candidate_performance_model(
    db: Session = Depends(get_db)
):

    try:

        # Step 1: Prepare ML dataset
        X, y, df = get_ml_features_and_target(db)

        # Step 2: Check dataset availability
        if X is None or y is None:

            raise HTTPException(
                status_code=400,
                detail="No valid completed interview records found."
            )

        # Step 3: Train ML models
        training_result = train_ml_models(X, y)

        if training_result["status"] == "insufficient_data":

            return training_result

        # Step 4: Save best model
        save_result = save_ml_model(
            training_result["trained_model"]
        )

        if save_result["status"] != "success":

            raise HTTPException(
                status_code=500,
                detail=save_result["message"]
            )

        # Step 5: Remove model object from API response
        training_result.pop("trained_model", None)

        training_result["model_storage"] = "success"

        return training_result

    except HTTPException:

        raise

    except Exception as error:

        print("ML Training API Error:", str(error))

        raise HTTPException(
            status_code=500,
            detail="Unable to train ML model."
        )
