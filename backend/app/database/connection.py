from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, DeclarativeBase 

from backend.app.core.config import settings


# 1. Create database engine
engine = create_engine(
    settings.DATABASE_URL,
    echo=False
)


# 2. Create session factory
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


# 3. Base class for all database models
class Base(DeclarativeBase):
    pass

