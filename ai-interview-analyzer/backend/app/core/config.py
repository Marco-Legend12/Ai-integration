import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Project settings
    PROJECT_NAME: str = "AI Interview Readiness Analyzer"
    PROJECT_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Database settings
    DATABASE_URL: str = "sqlite:///./interview_analyzer.db"
    
    # File storage settings
    RECORDINGS_DIR: str = "../data/recordings"
    TRANSCRIPTS_DIR: str = "../data/transcripts"
    PROCESSED_DIR: str = "../data/processed"
    
    # API settings
    API_V1_STR: str = "/api/v1"
    
    # Security settings
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Whisper settings
    WHISPER_MODEL: str = "base"  # tiny, base, small, medium, large
    
    # Processing settings
    MAX_VIDEO_DURATION: int = 1800  # 30 minutes in seconds
    MIN_VIDEO_DURATION: int = 30    # 30 seconds minimum
    
    class Config:
        env_file = ".env"


settings = Settings()