
from contextlib import asynccontextmanager
from fastapi import FastAPI

from backend.app.core.config import APP_NAME, APP_VERSION
from backend.app.database.connection import Base, engine
from backend.app.database import models

from backend.app.api.routes.health import router as health_router
from backend.app.api.routes.resume import router as resume_router
from backend.app.api.routes.interview import router as interview_router
from backend.app.api.routes.voice import router as voice_router
from backend.app.api.routes.analytics import router as analytics_router

# ML APIs
from backend.app.api.routes.ml_prediction import router as ml_prediction_router
from backend.app.api.routes.ml_training import router as ml_training_router


# ==================================================
# APPLICATION LIFESPAN
# ==================================================

@asynccontextmanager
async def lifespan(app: FastAPI):

    Base.metadata.create_all(bind=engine)

    yield


# ==================================================
# FASTAPI APPLICATION
# ==================================================

app = FastAPI(
    title=APP_NAME,
    description="AI-powered Mock Interview Preparation Platform",
    version=APP_VERSION,
    lifespan=lifespan
)


# ==================================================
# HEALTH API
# ==================================================

app.include_router(
    health_router,
    prefix="/api/v1",
    tags=["System"]
)


# ==================================================
# RESUME ANALYZER API
# ==================================================

app.include_router(
    resume_router,
    prefix="/api/v1/resume",
    tags=["Resume Analyzer"]
)


# ==================================================
# MOCK INTERVIEW API
# ==================================================

app.include_router(
    interview_router,
    prefix="/api/v1/interview",
    tags=["Mock Interview"]
)


# ==================================================
# VOICE INTERVIEW API
# ==================================================

app.include_router(
    voice_router
)


# ==================================================
# INTERVIEW ANALYTICS API
# ==================================================

app.include_router(
    analytics_router,
    prefix="/api/v1/analytics",
    tags=["Interview Analytics"]
)


# ==================================================
# ML PREDICTION API
# ==================================================

app.include_router(
    ml_prediction_router,
    prefix="/api/v1/ml",
    tags=["ML Performance Prediction"]
)


# ==================================================
# ML MODEL TRAINING API
# ==================================================

app.include_router(
    ml_training_router,
    prefix="/api/v1/ml",
    tags=["ML Model Training"]
)


# ==================================================
# ROOT API
# ==================================================

@app.get("/")
def root():

    return {
        "message": "Welcome to AI Mock Interview Coach",
        "version": APP_VERSION,
        "documentation": "/docs"
    }
