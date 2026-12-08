
import numpy as np

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

from sklearn.model_selection import train_test_split

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor
)

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


# ==================================================
# TRAIN AND COMPARE ML MODELS
# ==================================================

def train_ml_models(X, y):

    if X is None or y is None or len(X) < 20:

        return {
            "status": "insufficient_data",
            "message": "At least 20 interview records are required for this initial training experiment.",
            "available_records": 0 if X is None else len(X),
            "minimum_records": 20
        }

    # --------------------------------------------------
    # FEATURE PREPROCESSING
    # --------------------------------------------------

    categorical_features = [
        "target_role",
        "topic",
        "difficulty",
        "mode"
    ]

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "categorical",
                Pipeline([
                    (
                        "imputer",
                        SimpleImputer(strategy="most_frequent")
                    ),
                    (
                        "encoder",
                        OneHotEncoder(handle_unknown="ignore")
                    )
                ]),
                categorical_features
            )
        ]
    )

    # --------------------------------------------------
    # TRAIN TEST SPLIT
    # --------------------------------------------------

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42
    )

    # --------------------------------------------------
    # DEFINE MODELS
    # --------------------------------------------------

    models = {

        "Linear Regression": LinearRegression(),

        "Random Forest": RandomForestRegressor(
            n_estimators=100,
            random_state=42
        ),

        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=100,
            learning_rate=0.05,
            max_depth=2,
            random_state=42
        )
    }

    results = []

    best_model = None
    best_mae = float("inf")
    best_model_name = None

    # --------------------------------------------------
    # MODEL TRAINING AND EVALUATION
    # --------------------------------------------------

    for model_name, algorithm in models.items():

        pipeline = Pipeline([

            ("preprocessor", preprocessor),

            ("model", algorithm)

        ])

        pipeline.fit(X_train, y_train)

        predictions = pipeline.predict(X_test)

        mae = mean_absolute_error(
            y_test,
            predictions
        )

        mse = mean_squared_error(
            y_test,
            predictions
        )

        rmse = float(np.sqrt(mse))

        r2 = r2_score(
            y_test,
            predictions
        )

        results.append({

            "model": model_name,

            "MAE": round(float(mae), 3),

            "MSE": round(float(mse), 3),

            "RMSE": round(rmse, 3),

            "R2_Score": round(float(r2), 3)

        })

        if mae < best_mae:

            best_mae = mae

            best_model = pipeline

            best_model_name = model_name

    # --------------------------------------------------
    # FINAL RESPONSE
    # --------------------------------------------------

    return {

        "status": "success",

        "training_records": len(X_train),

        "testing_records": len(X_test),

        "best_model": best_model_name,

        "best_mae": round(float(best_mae), 3),

        "model_results": results,

        "trained_model": best_model

    }
