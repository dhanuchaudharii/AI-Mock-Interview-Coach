
from backend.app.database.connection import SessionLocal

from backend.app.services.ml_prediction_service import (
    get_ml_features_and_target
)


db = SessionLocal()

try:

    X, y, df = get_ml_features_and_target(db)

    print("\n========== ML DATASET TEST ==========")

    print("\nTotal Records:", len(df))

    print("\nDataset:")
    print(df)

    if X is not None:

        print("\nInput Features (X):")
        print(X)

        print("\nPrediction Target (y):")
        print(y)

        print("\nDataset Shape:", X.shape)

        print("\nML Dataset Prepared Successfully!")

    else:

        print("\nNo valid training records found.")

finally:
    db.close()
