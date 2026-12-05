from collections.abc import Generator
from pathlib import Path

from app.core.models.base import Base
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

# Database location
DATABASE_PATH = Path(__file__).resolve().parents[2] / "personal_finance.db"

DATABASE_URL = f"sqlite:///{DATABASE_PATH}"


# Database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)


# Database sessions
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


# Dependency for database sessions
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
