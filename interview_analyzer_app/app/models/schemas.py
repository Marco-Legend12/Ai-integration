from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class AnalysisResultResponse(BaseModel):
    """Response model for analysis results"""
    id: int
    session_id: str
    video_filename: str
    overall_confidence: float
    
    # Speech metrics
    words_per_minute: int
    total_words: int
    filler_word_count: int
    filler_word_rate: float
    average_pause_duration: float
    long_pause_count: int
    
    # Facial metrics
    eye_contact_score: float
    face_orientation_stability: float
    smile_frequency: float
    head_movement_variance: float
    
    # Raw data
    raw_transcript: Optional[str]
    json_feedback: Optional[str]
    
    # Metadata
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UploadResponse(BaseModel):
    """Response model for upload endpoint"""
    session_id: str
    message: str
    video_filename: str


class ErrorResponse(BaseModel):
    """Error response model"""
    detail: str