from sqlalchemy.orm import Session
from typing import Dict
import json
from datetime import datetime

# Lazy-import heavy processing modules inside the class to avoid import-time
# failures when optional heavy dependencies are not installed.
AudioProcessor = None
VideoProcessor = None
AnalysisComposer = None
from app.models.database import Interview, AnalysisResult, FillerWord, Pause
from app.models.schemas import AnalysisResultResponse


class InterviewAnalyzer:
    def __init__(self):
        """Initialize all processing services"""
        # Import heavy modules lazily
        global AudioProcessor, VideoProcessor, AnalysisComposer
        if AudioProcessor is None or VideoProcessor is None or AnalysisComposer is None:
            from app.services.audio_processor import AudioProcessor as _AudioProcessor
            from app.services.video_processor import VideoProcessor as _VideoProcessor
            from app.services.confidence_analyzer import AnalysisComposer as _AnalysisComposer
            AudioProcessor = _AudioProcessor
            VideoProcessor = _VideoProcessor
            AnalysisComposer = _AnalysisComposer

        self.audio_processor = AudioProcessor()
        self.video_processor = VideoProcessor()
        self.analysis_composer = AnalysisComposer()
    
    def process_interview(self, session_id: str, db: Session) -> AnalysisResultResponse:
        """Main processing pipeline for interview analysis"""
        # Get interview record
        interview = db.query(Interview).filter(Interview.id == session_id).first()
        if not interview:
            raise ValueError(f"Interview session {session_id} not found")
        
        if not interview.video_file_path:
            raise ValueError("No video file found for this interview")
        
        # Update status to analyzing
        interview.status = "analyzing"
        db.commit()
        
        try:
            # Process audio
            speech_analysis = self.audio_processor.analyze_speech_patterns(interview.video_file_path)
            
            # Process video
            facial_analysis = self.video_processor.analyze_facial_metrics(interview.video_file_path)
            
            # Compose final analysis
            analysis_result = self.analysis_composer.compose_analysis(
                speech_analysis, facial_analysis, session_id
            )
            
            # Generate JSON feedback
            json_feedback = self.analysis_composer.generate_json_feedback(analysis_result)
            
            # Save to database
            db_analysis = AnalysisResult(
                interview_id=session_id,
                overall_confidence=analysis_result.overall_confidence,
                words_per_minute=analysis_result.speech_metrics.words_per_minute,
                total_words=analysis_result.speech_metrics.total_words,
                filler_word_count=analysis_result.speech_metrics.filler_word_count,
                filler_word_rate=analysis_result.speech_metrics.filler_word_rate,
                average_pause_duration=analysis_result.speech_metrics.average_pause_duration,
                long_pause_count=analysis_result.speech_metrics.long_pause_count,
                eye_contact_score=analysis_result.facial_metrics.eye_contact_score,
                face_orientation_stability=analysis_result.facial_metrics.face_orientation_stability,
                smile_frequency=analysis_result.facial_metrics.smile_frequency,
                head_movement_variance=analysis_result.facial_metrics.head_movement_variance,
                raw_transcript=speech_analysis['transcript'],
                json_feedback=json_feedback,
                created_at=datetime.utcnow()
            )
            
            db.add(db_analysis)
            db.commit()
            db.refresh(db_analysis)
            
            # Save detailed filler words
            for filler_word in analysis_result.filler_words:
                db_filler = FillerWord(
                    analysis_id=db_analysis.id,
                    word=filler_word.word,
                    timestamp=filler_word.timestamp,
                    duration=filler_word.duration
                )
                db.add(db_filler)
            
            # Save detailed pauses
            for pause in analysis_result.pauses:
                db_pause = Pause(
                    analysis_id=db_analysis.id,
                    start_time=pause['start_time'],
                    end_time=pause['end_time'],
                    duration=pause['duration']
                )
                db.add(db_pause)
            
            db.commit()
            
            # Update interview status
            interview.status = "completed"
            db.commit()
            
            return AnalysisResultResponse.model_validate(db_analysis)
            
        except Exception as e:
            # Update status to failed
            interview.status = "failed"
            db.commit()
            raise Exception(f"Analysis failed: {str(e)}")
    
    def get_analysis_status(self, session_id: str, db: Session) -> Dict:
        """Get current analysis status for an interview"""
        interview = db.query(Interview).filter(Interview.id == session_id).first()
        if not interview:
            raise ValueError(f"Interview session {session_id} not found")
        
        analysis = db.query(AnalysisResult).filter(AnalysisResult.interview_id == session_id).first()
        
        return {
            "session_id": session_id,
            "status": interview.status,
            "analysis_completed": analysis is not None,
            "analysis_id": analysis.id if analysis else None
        }