"""
Configuration settings for Yoronaur backend application
"""

import os
from functools import lru_cache
from typing import List, Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True
    )
    
    # Environment
    ENVIRONMENT: str = Field(default="development", description="Environment (development, staging, production)")
    DEBUG: bool = Field(default=True, description="Debug mode")
    
    # API Configuration
    API_URL: str = Field(default="http://localhost:8000", description="API base URL")
    API_VERSION: str = Field(default="v1", description="API version")
    
    # CORS
    ALLOWED_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:3001"],
        description="Allowed CORS origins"
    )
    
    # Database
    DATABASE_URL: str = Field(
        default="postgresql://postgres:password@localhost:5432/yoronaur",
        description="PostgreSQL database URL"
    )
    DATABASE_POOL_SIZE: int = Field(default=10, description="Database connection pool size")
    DATABASE_MAX_OVERFLOW: int = Field(default=20, description="Database max overflow")
    
    # Redis
    REDIS_URL: str = Field(
        default="redis://localhost:6379/0",
        description="Redis URL for caching"
    )
    REDIS_TTL: int = Field(default=3600, description="Default Redis TTL in seconds")
    
    # Security
    SECRET_KEY: str = Field(
        default="your-super-secret-key-change-in-production",
        description="Secret key for JWT tokens"
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        default=30,
        description="Access token expiration in minutes"
    )
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(
        default=7,
        description="Refresh token expiration in days"
    )
    ALGORITHM: str = Field(default="HS256", description="JWT algorithm")
    
    # Google Cloud
    GOOGLE_CLOUD_PROJECT: str = Field(
        default="yoronaur-dev",
        description="Google Cloud Project ID"
    )
    GOOGLE_APPLICATION_CREDENTIALS: Optional[str] = Field(
        default=None,
        description="Path to Google Cloud credentials JSON file"
    )
    
    # Google OAuth
    GOOGLE_OAUTH_CLIENT_ID: Optional[str] = Field(
        default=None,
        description="Google OAuth client ID"
    )
    GOOGLE_OAUTH_CLIENT_SECRET: Optional[str] = Field(
        default=None,
        description="Google OAuth client secret"
    )
    
    # AI Services
    VERTEX_AI_PROJECT: str = Field(
        default="yoronaur-dev",
        description="Vertex AI project ID"
    )
    VERTEX_AI_LOCATION: str = Field(
        default="us-central1",
        description="Vertex AI location"
    )
    DOCUMENT_AI_PROCESSOR_ID: Optional[str] = Field(
        default=None,
        description="Document AI processor ID"
    )
    
    # File Storage
    MAX_FILE_SIZE: int = Field(
        default=10 * 1024 * 1024,  # 10MB
        description="Maximum file size in bytes"
    )
    UPLOAD_DIR: str = Field(
        default="./uploads",
        description="Local upload directory"
    )
    GCS_BUCKET_NAME: Optional[str] = Field(
        default=None,
        description="Google Cloud Storage bucket name"
    )
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = Field(
        default=100,
        description="Rate limit requests per minute"
    )
    RATE_LIMIT_WINDOW: int = Field(
        default=60,
        description="Rate limit window in seconds"
    )
    
    # Logging
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")
    
    # Email (for notifications)
    SMTP_HOST: Optional[str] = Field(default=None, description="SMTP host")
    SMTP_PORT: int = Field(default=587, description="SMTP port")
    SMTP_USERNAME: Optional[str] = Field(default=None, description="SMTP username")
    SMTP_PASSWORD: Optional[str] = Field(default=None, description="SMTP password")
    FROM_EMAIL: str = Field(
        default="noreply@yoronaur.com",
        description="From email address"
    )
    
    # Monitoring
    SENTRY_DSN: Optional[str] = Field(default=None, description="Sentry DSN for error tracking")
    
    # Feature Flags
    ENABLE_VOICE_INTERFACE: bool = Field(
        default=True,
        description="Enable voice interface features"
    )
    ENABLE_MULTILINGUAL: bool = Field(
        default=True,
        description="Enable multilingual support"
    )
    ENABLE_ANALYTICS: bool = Field(
        default=True,
        description="Enable analytics tracking"
    )
    
    @property
    def database_url_async(self) -> str:
        """Get async database URL"""
        return self.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")
    
    @property
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.ENVIRONMENT.lower() == "production"
    
    @property
    def is_development(self) -> bool:
        """Check if running in development"""
        return self.ENVIRONMENT.lower() == "development"
    
    def get_cors_origins(self) -> List[str]:
        """Get CORS origins based on environment"""
        if self.is_production:
            return ["https://yoronaur.com", "https://app.yoronaur.com"]
        return self.ALLOWED_ORIGINS


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
