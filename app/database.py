"""
Database Configuration for Task Tracker API
"""
from sqlmodel import SQLModel, create_engine, Session

# SQLite database file location
DATABASE_URL = "sqlite:///./tasks.db"

# Create engine with SQLite
engine = create_engine(
    DATABASE_URL,
    echo=True,  # Set to False in production
    connect_args={"check_same_thread": False}  # Required for SQLite
)


def create_db_and_tables():
    """Create database tables"""
    SQLModel.metadata.create_all(engine)


def get_session():
    """Dependency to get database session"""
    with Session(engine) as session:
        yield session
