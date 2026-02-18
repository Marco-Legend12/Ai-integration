import uuid
import json
from sqlalchemy.orm import Session
from app.database import AnalysisResult
from app.services.audio_processor_simple import AudioProcessor
from app.services.video_processor import VideoProcessor


class AnalysisService:
    """Orchestrates the complete analysis pipeline"""
    
    def __init__(self):
        self.audio_processor = AudioProcessor()
        self.video_processor = VideoProcessor()
    
    def process_interview(self, video_path: str, video_filename: str, db: Session) -> dict:
        """
        Complete interview analysis pipeline
        
        Args:
            video_path (str): Path to uploaded video file
            video_filename (str): Original filename
            db (Session): Database session
            
        Returns:
            dict: Analysis result data
        """
        session_id = str(uuid.uuid4())
        
        try:
            # Run audio analysis
            speech_analysis = self.audio_processor.analyze_speech(video_path)
            
            # Run facial analysis
            facial_analysis = self.video_processor.analyze_facial_metrics(video_path)
            
            # Calculate overall confidence (simple average for demo)
            overall_confidence = self._calculate_confidence(
                speech_analysis, facial_analysis
            )
            
            # Create JSON feedback
            json_feedback = self._generate_feedback(
                speech_analysis, facial_analysis, overall_confidence
            )
            
            # Save to database
            db_result = AnalysisResult(
                session_id=session_id,
                video_filename=video_filename,
                overall_confidence=overall_confidence,
                words_per_minute=speech_analysis['words_per_minute'],
                total_words=speech_analysis['total_words'],
                filler_word_count=speech_analysis['filler_word_count'],
                filler_word_rate=speech_analysis['filler_word_rate'],
                average_pause_duration=speech_analysis['average_pause_duration'],
                long_pause_count=speech_analysis['long_pause_count'],
                eye_contact_score=facial_analysis['eye_contact_score'],
                face_orientation_stability=facial_analysis['face_orientation_stability'],
                smile_frequency=facial_analysis['smile_frequency'],
                head_movement_variance=facial_analysis['head_movement_variance'],
                raw_transcript=speech_analysis['transcript'],
                json_feedback=json_feedback
            )
            
            db.add(db_result)
            db.commit()
            db.refresh(db_result)
            
            return db_result.to_dict()
            
        except Exception as e:
            db.rollback()
            raise Exception(f"Analysis failed: {str(e)}")
    
    def _calculate_confidence(self, speech_metrics: dict, facial_metrics: dict) -> float:
        """Calculate overall confidence score"""
        # Simple weighted average for demonstration
        weights = {
            'wpm': 0.2,
            'filler_words': 0.2,
            'pauses': 0.15,
            'eye_contact': 0.25,
            'face_stability': 0.1,
            'smile': 0.1
        }
        
        # Normalize metrics to 0-100 scale
        wpm_score = self._score_wpm(speech_metrics['words_per_minute'])
        filler_score = max(0, 100 - speech_metrics['filler_word_rate'] * 10)
        pause_score = max(0, 100 - speech_metrics['long_pause_count'] * 10)
        eye_score = facial_metrics['eye_contact_score']
        stability_score = facial_metrics['face_orientation_stability']
        smile_score = self._score_smile(facial_metrics['smile_frequency'])
        
        # Calculate weighted average
        confidence = (
            wpm_score * weights['wpm'] +
            filler_score * weights['filler_words'] +
            pause_score * weights['pauses'] +
            eye_score * weights['eye_contact'] +
            stability_score * weights['face_stability'] +
            smile_score * weights['smile']
        )
        
        return round(confidence, 1)
    
    def _score_wpm(self, wpm: int) -> float:
        """Score words per minute (optimal: 120-160)"""
        if 120 <= wpm <= 160:
            return 100
        elif 100 <= wpm < 120 or 160 < wpm <= 180:
            return 80
        else:
            return max(0, 100 - abs(wpm - 140) * 1.5)
    
    def _score_smile(self, smile_freq: float) -> float:
        """Score smile frequency (optimal: 0.5-2.0)"""
        if 0.5 <= smile_freq <= 2.0:
            return 100
        elif 0.1 <= smile_freq < 0.5 or 2.0 < smile_freq <= 3.0:
            return 70
        else:
            return 50
    
    def _generate_feedback(self, speech_metrics: dict, facial_metrics: dict, 
                          confidence: float) -> str:
        """Generate structured JSON feedback"""
        feedback = {
            "overall_score": confidence,
            "strengths": self._identify_strengths(speech_metrics, facial_metrics),
            "improvements": self._identify_improvements(speech_metrics, facial_metrics),
            "metrics": {
                "speech": {
                    "wpm": speech_metrics['words_per_minute'],
                    "filler_rate": speech_metrics['filler_word_rate'],
                    "long_pauses": speech_metrics['long_pause_count']
                },
                "facial": {
                    "eye_contact": facial_metrics['eye_contact_score'],
                    "stability": facial_metrics['face_orientation_stability'],
                    "smile_frequency": facial_metrics['smile_frequency']
                }
            }
        }
        return json.dumps(feedback, indent=2)
    
    def _identify_strengths(self, speech_metrics: dict, facial_metrics: dict) -> list:
        """Identify interview strengths"""
        strengths = []
        
        if 120 <= speech_metrics['words_per_minute'] <= 160:
            strengths.append("Clear speaking pace")
        
        if speech_metrics['filler_word_rate'] <= 2:
            strengths.append("Minimal verbal disfluencies")
        
        if facial_metrics['eye_contact_score'] >= 70:
            strengths.append("Good eye contact")
        
        if facial_metrics['face_orientation_stability'] >= 80:
            strengths.append("Stable presentation")
        
        return strengths[:3]
    
    def _identify_improvements(self, speech_metrics: dict, facial_metrics: dict) -> list:
        """Identify areas for improvement"""
        improvements = []
        
        if speech_metrics['words_per_minute'] < 100:
            improvements.append("Increase speaking pace")
        elif speech_metrics['words_per_minute'] > 180:
            improvements.append("Slow down speech")
        
        if speech_metrics['filler_word_rate'] > 3:
            improvements.append("Reduce filler words")
        
        if facial_metrics['eye_contact_score'] < 60:
            improvements.append("Maintain more eye contact")
        
        if speech_metrics['long_pause_count'] > 3:
            improvements.append("Reduce long pauses")
        
        return improvements[:3]