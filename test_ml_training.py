
from backend.app.database.connection import SessionLocal

from backend.app.services.ml_prediction_service import (
    get_ml_features_and_target
)

from backend.app.services.ml_model_training import (
    train_ml_models
)


db = SessionLocal()

try:

    # Prepare dataset
    X, y, df = get_ml_features_and_target(db)

    print("\n========== ML TRAINING TEST ==========")

    print("Available Records:", len(df))

    # Train models
    result = train_ml_models(X, y)

    print("\nTraining Result:")

    for key, value in result.items():

        if key != "trained_model":
            print(f"{key}: {value}")

finally:

    db.close()
