"""
Database configuration and setup for the Lab Portal application.
Uses SQLAlchemy with PostgreSQL.
"""
import logging
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker, Session
from sqlalchemy.pool import NullPool

from src.core.config import settings

logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    """Base class for all database models"""
    pass


# Create engine - using psycopg2 for simplicity
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
)

# Create session maker
SessionLocal = sessionmaker(
    engine,
    class_=Session,
    expire_on_commit=False,
    autoflush=True,
    autocommit=False,
)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency function to get database session.
    Use this as a FastAPI dependency.
    """
    session = SessionLocal()
    try:
        yield session
    except Exception as e:
        logger.error(f"Database session error: {e}")
        session.rollback()
        raise
    finally:
        session.close()


def create_tables():
    """Create all database tables"""
    try:
        # Import all models to ensure they are registered with Base
        from src.models import (
            sample, report, vendor, customer, lab_user, notification_log
        )
        
        # Drop all tables in development mode (uncomment if needed)
        # if settings.DEBUG:
        #     Base.metadata.drop_all(bind=engine)
        
        # Create all tables (checkfirst=True avoids duplicate creation errors)
        Base.metadata.create_all(bind=engine, checkfirst=True)
            
        logger.info("Database tables created successfully")
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
        raise


def close_db_connection():
    """Close database connection"""
    engine.dispose()
    logger.info("Database connection closed")