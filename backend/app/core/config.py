
import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[3]

load_dotenv(PROJECT_ROOT / ".env")

APP_NAME = os.getenv("APP_NAME", "AI Mock Interview Coach")
APP_VERSION = "1.0.0"

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{(PROJECT_ROOT / 'data' / 'interview_coach.db').as_posix()}"
)

FRONTEND_URL = os.getenv(
    "FRONTEND_URL", "http://localhost:8501"
)

OLLAMA_URL = os.getenv(
    "OLLAMA_URL", "http://localhost:11434"
)
