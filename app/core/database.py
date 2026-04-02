import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.tool import Base

DB_USER = "postgres"
DB_PSWD = "postgres"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "tool_builder"

DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/tool_builder"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False, 
    autoflush=False, 
)

def init_db():
    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()