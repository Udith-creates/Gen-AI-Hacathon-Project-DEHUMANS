"""
Database configuration and connection management
"""

import asyncio
from typing import AsyncGenerator
from sqlalchemy import MetaData, create_engine
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import structlog

from app.core.config import get_settings

logger = structlog.get_logger()

# Database configuration
settings = get_settings()

# SQLAlchemy async engine
async_engine = create_async_engine(
    settings.database_url_async,
    echo=settings.is_development,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    pool_pre_ping=True,
    pool_recycle=3600,
)

# Session factory
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)

# Sync engine for migrations
sync_engine = create_engine(settings.DATABASE_URL, echo=settings.is_development)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=sync_engine)

# Base class for models
Base = declarative_base()

# Metadata for migrations
metadata = MetaData()


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency to get async database session
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error("Database session error", error=str(e))
            raise
        finally:
            await session.close()


def get_sync_session():
    """
    Get synchronous database session for migrations
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def init_db():
    """
    Initialize database connection and create tables
    """
    try:
        # Import all models to ensure they are registered
        from app.models import user, document, analysis  # noqa
        
        # Create tables
        async with async_engine.begin() as conn:
            # Check connection
            await conn.execute(sqlalchemy.text("SELECT 1"))
            logger.info("Database connection established")
            
            # Create tables if they don't exist
            await conn.run_sync(Base.metadata.create_all)
            logger.info("Database tables initialized")
            
    except Exception as e:
        logger.error("Failed to initialize database", error=str(e))
        raise


async def close_db():
    """
    Close database connections
    """
    try:
        await async_engine.dispose()
        logger.info("Database connections closed")
    except Exception as e:
        logger.error("Error closing database connections", error=str(e))


# Database utilities
class DatabaseManager:
    """Database manager for common operations"""
    
    def __init__(self):
        self.async_engine = async_engine
        self.session_factory = AsyncSessionLocal
    
    async def execute_query(self, query: str, params: dict = None):
        """Execute a raw SQL query"""
        async with self.session_factory() as session:
            result = await session.execute(query, params or {})
            await session.commit()
            return result
    
    async def health_check(self) -> bool:
        """Check database health"""
        try:
            async with self.session_factory() as session:
                await session.execute(sqlalchemy.text("SELECT 1"))
                return True
        except Exception as e:
            logger.error("Database health check failed", error=str(e))
            return False
    
    async def get_table_count(self, table_name: str) -> int:
        """Get count of rows in a table"""
        async with self.session_factory() as session:
            result = await session.execute(
                sqlalchemy.text(f"SELECT COUNT(*) FROM {table_name}")
            )
            return result.scalar()


# Global database manager instance
db_manager = DatabaseManager()

# Legacy database object for compatibility
database = db_manager
