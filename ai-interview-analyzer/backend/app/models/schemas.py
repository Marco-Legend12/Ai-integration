from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class InterviewCreate(BaseModel):
    candidate_name: str
    position: str
    company: Optional[str] = None


class InterviewResponse(BaseModel):
    id: str
    candidate_name: str
    position: str
    company: Optional[str]
    created_at: datetime
    status: str
    
    class Config:
        from_attributes = True


class FillerWordInstance(BaseModel):
    word: str
    timestamp: float
    duration: float


class PauseInstance(BaseModel):
    start_time: float
    end_time: float
    duration: float


class SpeechMetrics(BaseModel):
    words_per_minute: int
    total_words: int
    filler_word_count: int
    filler_word_rate: float
    average_pause_duration: float
    long_pause_count: int


class FacialMetrics(BaseModel):
    eye_contact_score: float
    face_orientation_stability: float
    smile_frequency: float
    head_movement_variance: float
    confidence_indicators: List[str]


class AnalysisResult(BaseModel):
    session_id: str
    overall_confidence: float
    speech_metrics: SpeechMetrics
    facial_metrics: FacialMetrics
    filler_words: List[FillerWordInstance]
    pauses: List[PauseInstance]
    recommendations: List[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class AnalysisResultResponse(BaseModel):
    id: int
    interview_id: str
    overall_confidence: float
    words_per_minute: int
    total_words: int
    filler_word_count: int
    filler_word_rate: float
    average_pause_duration: float
    long_pause_count: int
    eye_contact_score: float
    face_orientation_stability: float
    smile_frequency: float
    head_movement_variance: float
    raw_transcript: Optional[str]
    json_feedback: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True