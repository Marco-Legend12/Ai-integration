from typing import Dict, List, Tuple
from app.models.schemas import SpeechMetrics, FacialMetrics, AnalysisResult


class ConfidenceAnalyzer:
    def __init__(self):
        """Initialize confidence analyzer with scoring weights"""
        self.weights = {
            'speech_fluency': 0.30,      # WPM in optimal range (120-160)
            'filler_words': 0.20,        # Low filler word rate
            'pauses': 0.15,              # Minimal long pauses
            'eye_contact': 0.20,         # High eye contact score
            'face_stability': 0.10,      # Stable face orientation
            'smile_frequency': 0.05      # Natural smiling
        }
    
    def calculate_confidence_score(self, speech_metrics: SpeechMetrics, 
                                 facial_metrics: FacialMetrics) -> Tuple[float, Dict[str, float]]:
        """
        Calculate overall confidence score (0-100) based on weighted metrics
        Returns tuple of (total_score, component_scores)
        """
        scores = {}
        
        # Speech Fluency Score (0-100)
        wpm = speech_metrics.words_per_minute
        if 120 <= wpm <= 160:
            scores['speech_fluency'] = 100
        elif 100 <= wpm < 120 or 160 < wpm <= 180:
            scores['speech_fluency'] = 80
        else:
            scores['speech_fluency'] = max(0, 100 - abs(wpm - 140) * 2)
        
        # Filler Words Score (inverse - fewer is better)
        filler_rate = speech_metrics.filler_word_rate
        if filler_rate <= 1:
            scores['filler_words'] = 100
        elif filler_rate <= 3:
            scores['filler_words'] = 70
        elif filler_rate <= 5:
            scores['filler_words'] = 40
        else:
            scores['filler_words'] = max(0, 100 - (filler_rate * 10))
        
        # Pauses Score
        long_pauses = speech_metrics.long_pause_count
        if long_pauses == 0:
            scores['pauses'] = 100
        elif long_pauses <= 2:
            scores['pauses'] = 80
        elif long_pauses <= 5:
            scores['pauses'] = 50
        else:
            scores['pauses'] = max(0, 100 - (long_pauses * 10))
        
        # Eye Contact Score (from facial analysis)
        scores['eye_contact'] = facial_metrics.eye_contact_score
        
        # Face Stability Score
        scores['face_stability'] = facial_metrics.face_orientation_stability
        
        # Smile Frequency Score
        smile_freq = facial_metrics.smile_frequency
        if 0.5 <= smile_freq <= 2.0:
            scores['smile_frequency'] = 100  # Natural smiling
        elif 0.1 <= smile_freq < 0.5 or 2.0 < smile_freq <= 3.0:
            scores['smile_frequency'] = 70
        else:
            scores['smile_frequency'] = 50
        
        # Calculate weighted average
        total_score = sum(scores[key] * self.weights[key] for key in self.weights)
        
        return round(total_score, 1), scores
    
    def generate_recommendations(self, speech_metrics: SpeechMetrics, 
                               facial_metrics: FacialMetrics, 
                               component_scores: Dict[str, float]) -> List[str]:
        """Generate personalized improvement recommendations"""
        recommendations = []
        
        # Speech-related recommendations
        if component_scores['speech_fluency'] < 70:
            if speech_metrics.words_per_minute < 120:
                recommendations.append("Try to speak slightly faster to improve fluency")
            else:
                recommendations.append("Consider slowing down your speech pace")
        
        if component_scores['filler_words'] < 70:
            recommendations.append("Practice reducing filler words like 'uh', 'um', and 'like'")
        
        if component_scores['pauses'] < 70:
            recommendations.append("Work on reducing long pauses during your responses")
        
        # Facial/bodily recommendations
        if component_scores['eye_contact'] < 70:
            recommendations.append("Maintain better eye contact with the camera")
        
        if component_scores['face_stability'] < 70:
            recommendations.append("Try to keep your head more stable during speaking")
        
        if component_scores['smile_frequency'] < 50:
            recommendations.append("Show more natural smiling to appear more confident")
        
        # Positive reinforcement
        strong_areas = []
        if component_scores['speech_fluency'] >= 80:
            strong_areas.append("speech fluency")
        if component_scores['eye_contact'] >= 80:
            strong_areas.append("eye contact")
        if component_scores['face_stability'] >= 80:
            strong_areas.append("head stability")
        
        if strong_areas:
            recommendations.insert(0, f"Your strengths include: {', '.join(strong_areas)}")
        
        # Overall confidence level
        avg_score = sum(component_scores.values()) / len(component_scores)
        if avg_score >= 80:
            recommendations.append("Overall excellent interview performance!")
        elif avg_score >= 60:
            recommendations.append("Good foundation with room for improvement")
        else:
            recommendations.append("Focus on building confidence through practice")
        
        return recommendations


class AnalysisComposer:
    def __init__(self):
        """Initialize analysis composer"""
        self.confidence_analyzer = ConfidenceAnalyzer()
    
    def compose_analysis(self, speech_analysis: Dict, facial_analysis: Dict, 
                        session_id: str) -> AnalysisResult:
        """Combine all analysis components into final result"""
        # Create speech metrics object
        speech_metrics = SpeechMetrics(
            words_per_minute=speech_analysis['words_per_minute'],
            total_words=speech_analysis['total_words'],
            filler_word_count=speech_analysis['filler_word_count'],
            filler_word_rate=speech_analysis['filler_word_rate'],
            average_pause_duration=speech_analysis['average_pause_duration'],
            long_pause_count=speech_analysis['long_pause_count']
        )
        
        # Create facial metrics object
        facial_metrics = FacialMetrics(
            eye_contact_score=facial_analysis['eye_contact_score'],
            face_orientation_stability=facial_analysis['face_orientation_stability'],
            smile_frequency=facial_analysis['smile_frequency'],
            head_movement_variance=facial_analysis['head_movement_variance'],
            confidence_indicators=facial_analysis['confidence_indicators']
        )
        
        # Calculate confidence score
        overall_confidence, component_scores = self.confidence_analyzer.calculate_confidence_score(
            speech_metrics, facial_metrics
        )
        
        # Generate recommendations
        recommendations = self.confidence_analyzer.generate_recommendations(
            speech_metrics, facial_metrics, component_scores
        )
        
        # Create final analysis result
        from datetime import datetime
        analysis_result = AnalysisResult(
            session_id=session_id,
            overall_confidence=overall_confidence,
            speech_metrics=speech_metrics,
            facial_metrics=facial_metrics,
            filler_words=speech_analysis['filler_words'],
            pauses=speech_analysis['pauses'],
            recommendations=recommendations,
            created_at=datetime.utcnow()
        )
        
        return analysis_result
    
    def generate_json_feedback(self, analysis_result: AnalysisResult) -> str:
        """Generate structured JSON feedback for frontend display"""
        import json
        
        feedback = {
            "session_id": analysis_result.session_id,
            "overall_score": analysis_result.overall_confidence,
            "timestamp": analysis_result.created_at.isoformat(),
            "metrics": {
                "speech": {
                    "words_per_minute": analysis_result.speech_metrics.words_per_minute,
                    "total_words": analysis_result.speech_metrics.total_words,
                    "filler_word_rate": analysis_result.speech_metrics.filler_word_rate,
                    "long_pause_count": analysis_result.speech_metrics.long_pause_count
                },
                "facial": {
                    "eye_contact_score": analysis_result.facial_metrics.eye_contact_score,
                    "face_stability": analysis_result.facial_metrics.face_orientation_stability,
                    "smile_frequency": analysis_result.facial_metrics.smile_frequency
                }
            },
            "strengths": [ind for ind in analysis_result.facial_metrics.confidence_indicators 
                         if "good" in ind.lower() or "natural" in ind.lower() or "stable" in ind.lower()],
            "areas_for_improvement": analysis_result.recommendations[1:],  # Skip first positive note
            "overall_assessment": analysis_result.recommendations[0] if analysis_result.recommendations else ""
        }
        
        return json.dumps(feedback, indent=2)