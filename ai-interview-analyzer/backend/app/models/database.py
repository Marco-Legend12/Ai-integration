from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class Interview(Base):
    __tablename__ = "interviews"
    
    id = Column(String, primary_key=True, index=True)
    candidate_name = Column(String, nullable=False)
    position = Column(String, nullable=False)
    company = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    video_file_path = Column(String, nullable=True)
    status = Column(String, default="recorded")
    
    # Relationship to analysis result
    analysis_result = relationship("AnalysisResult", back_populates="interview", uselist=False)


class AnalysisResult(Base):
    __tablename__ = "analysis_results"
    
    id = Column(Integer, primary_key=True, index=True)
    interview_id = Column(String, ForeignKey("interviews.id"), unique=True)
    overall_confidence = Column(Float, nullable=False)
    words_per_minute = Column(Integer, nullable=False)
    total_words = Column(Integer, nullable=False)
    filler_word_count = Column(Integer, nullable=False)
    filler_word_rate = Column(Float, nullable=False)
    average_pause_duration = Column(Float, nullable=False)
    long_pause_count = Column(Integer, nullable=False)
    eye_contact_score = Column(Float, nullable=False)
    face_orientation_stability = Column(Float, nullable=False)
    smile_frequency = Column(Float, nullable=False)
    head_movement_variance = Column(Float, nullable=False)
    raw_transcript = Column(Text, nullable=True)
    json_feedback = Column(Text, nullable=True)  # Complete structured JSON
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship to interview
    interview = relationship("Interview", back_populates="analysis_result")
    
    # Relationships to detailed metrics
    filler_words = relationship("FillerWord", back_populates="analysis_result")
    pauses = relationship("Pause", back_populates="analysis_result")


class FillerWord(Base):
    __tablename__ = "filler_words"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analysis_results.id"))
    word = Column(String, nullable=False)
    timestamp = Column(Float, nullable=False)
    duration = Column(Float, nullable=False)
    
    analysis_result = relationship("AnalysisResult", back_populates="filler_words")


class Pause(Base):
    __tablename__ = "pauses"
    
    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analysis_results.id"))
    start_time = Column(Float, nullable=False)
    end_time = Column(Float, nullable=False)
    duration = Column(Float, nullable=False)
    
    analysis_result = relationship("AnalysisResult", back_populates="pauses")