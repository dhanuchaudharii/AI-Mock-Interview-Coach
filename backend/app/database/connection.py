
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from backend.app.core.config import DATABASE_URL, PROJECT_ROOT

# SQLite configuration
connect_args = {}

if DATABASE_URL.startswith("sqlite"):
    data_directory = PROJECT_ROOT / "data"
    data_directory.mkdir(parents=True, exist_ok=True)
    connect_args = {"check_same_thread": False}

# Database engine
engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    echo=False,
    pool_pre_ping=True
)

# Database session
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for database models
Base = declarative_base()


# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
