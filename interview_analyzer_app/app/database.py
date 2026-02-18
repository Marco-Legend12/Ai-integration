from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./interview_analyzer.db")

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class AnalysisResult(Base):
    """Database model for interview analysis results"""
    __tablename__ = "analysis_results"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, unique=True, index=True, nullable=False)
    video_filename = Column(String, nullable=False)
    overall_confidence = Column(Float, nullable=False)
    
    # Speech metrics
    words_per_minute = Column(Integer, nullable=False)
    total_words = Column(Integer, nullable=False)
    filler_word_count = Column(Integer, nullable=False)
    filler_word_rate = Column(Float, nullable=False)
    average_pause_duration = Column(Float, nullable=False)
    long_pause_count = Column(Integer, nullable=False)
    
    # Facial metrics
    eye_contact_score = Column(Float, nullable=False)
    face_orientation_stability = Column(Float, nullable=False)
    smile_frequency = Column(Float, nullable=False)
    head_movement_variance = Column(Float, nullable=False)
    
    # Raw data
    raw_transcript = Column(Text, nullable=True)
    json_feedback = Column(Text, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            "id": self.id,
            "session_id": self.session_id,
            "video_filename": self.video_filename,
            "overall_confidence": self.overall_confidence,
            "speech_metrics": {
                "words_per_minute": self.words_per_minute,
                "total_words": self.total_words,
                "filler_word_count": self.filler_word_count,
                "filler_word_rate": self.filler_word_rate,
                "average_pause_duration": self.average_pause_duration,
                "long_pause_count": self.long_pause_count
            },
            "facial_metrics": {
                "eye_contact_score": self.eye_contact_score,
                "face_orientation_stability": self.face_orientation_stability,
                "smile_frequency": self.smile_frequency,
                "head_movement_variance": self.head_movement_variance
            },
            "raw_transcript": self.raw_transcript,
            "json_feedback": self.json_feedback,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }