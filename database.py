import os
from sqlmodel import SQLModel, create_engine, Session
from dotenv import load_dotenv

load_dotenv()

# Defaults to a local SQLite file so the app runs with zero setup.
# For MySQL/PostgreSQL set DATABASE_URL in .env (see .env.example).
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./inventori.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, echo=False, pool_pre_ping=True, connect_args=connect_args)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session