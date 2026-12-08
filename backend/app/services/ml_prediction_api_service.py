
from backend.app.services.ml_model_storage import (
    load_ml_model,
    is_model_available
)


# ==================================================
# PREDICT CANDIDATE PERFORMANCE
# ==================================================

def predict_candidate_performance(
    target_role,
    topic,
    difficulty,
    mode
):

    # Check model availability
    if not is_model_available():

        return {
            "status": "model_not_available",
            "message": "No trained ML model found. Train the model first."
        }

    # Load trained model
    model = load_ml_model()

    if model is None:

        return {
            "status": "error",
            "message": "Unable to load trained ML model."
        }

    try:

        # Prepare input data
        input_data = [[
            target_role,
            topic,
            difficulty,
            mode
        ]]

        import pandas as pd

        input_df = pd.DataFrame(
            input_data,
            columns=[
                "target_role",
                "topic",
                "difficulty",
                "mode"
            ]
        )

        # Generate prediction
        predicted_score = float(
            model.predict(input_df)[0]
        )

        # Keep score within 0-10
        predicted_score = max(
            0,
            min(10, predicted_score)
        )

        # Classify predicted performance
        if predicted_score < 4:

            category = "Beginner"

        elif predicted_score < 7:

            category = "Intermediate"

        else:

            category = "Advanced"

        return {

            "status": "success",

            "predicted_score": round(
                predicted_score, 2
            ),

            "performance_category": category

        }

    except Exception as error:

        return {
            "status": "error",
            "message": str(error)
        }
