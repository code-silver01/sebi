"""
Database configuration — SQLite via SQLModel.
Single file database at backend/saathi.db.
"""

from sqlmodel import SQLModel, Session, create_engine
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "saathi.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(
    DATABASE_URL,
    echo=False,
    connect_args={"check_same_thread": False}
)


def create_db_and_tables():
    """Create all tables defined by SQLModel metadata."""
    SQLModel.metadata.create_all(engine)


def get_session():
    """FastAPI dependency that yields a database session."""
    with Session(engine) as session:
        yield session
