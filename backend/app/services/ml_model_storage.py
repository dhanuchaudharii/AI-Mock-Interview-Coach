
import os
import joblib


# ==================================================
# MODEL STORAGE CONFIGURATION
# ==================================================

MODEL_DIRECTORY = os.path.join(
    os.path.dirname(__file__),
    "trained_models"
)

MODEL_PATH = os.path.join(
    MODEL_DIRECTORY,
    "candidate_performance_model.pkl"
)


# ==================================================
# SAVE TRAINED MODEL
# ==================================================

def save_ml_model(model):

    try:

        os.makedirs(
            MODEL_DIRECTORY,
            exist_ok=True
        )

        joblib.dump(
            model,
            MODEL_PATH
        )

        return {
            "status": "success",
            "message": "ML model saved successfully.",
            "model_path": MODEL_PATH
        }

    except Exception as error:

        return {
            "status": "error",
            "message": str(error)
        }


# ==================================================
# LOAD TRAINED MODEL
# ==================================================

def load_ml_model():

    if not os.path.exists(MODEL_PATH):

        return None

    try:

        model = joblib.load(MODEL_PATH)

        return model

    except Exception as error:

        print("Model Loading Error:", str(error))

        return None


# ==================================================
# CHECK MODEL AVAILABILITY
# ==================================================

def is_model_available():

    return os.path.exists(MODEL_PATH)
