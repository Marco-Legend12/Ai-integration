import json
from typing import Dict, List, Tuple


class TechnicalInterviewFeedback:
    """
    Behavioral communication expert for technical interview analysis.
    Generates specific, actionable feedback based on interview metrics.
    """
    
    def __init__(self):
        """Initialize feedback generator."""
        pass
    
    def generate_feedback(self, analysis_data: Dict) -> Dict:
        """
        Generate comprehensive technical interview feedback.
        
        Args:
            analysis_data (Dict): Analysis JSON containing interview metrics
            
        Returns:
            Dict: Structured feedback with strengths, improvements, and score
        """
        # Extract key metrics
        metrics = self._extract_metrics(analysis_data)
        
        # Generate feedback components
        strengths = self._identify_strengths(metrics)
        improvements = self._identify_improvements(metrics)
        tips = self._generate_actionable_tips(metrics, improvements)
        readiness_score = self._calculate_readiness_score(metrics)
        
        # Compile final feedback
        feedback = {
            "readiness_score": readiness_score,
            "strengths": strengths,
            "improvement_areas": improvements,
            "actionable_tips": tips,
            "metrics_summary": metrics
        }
        
        return feedback
    
    def _extract_metrics(self, analysis_data: Dict) -> Dict:
        """
        Extract and normalize metrics from analysis data.
        
        Args:
            analysis_data (Dict): Raw analysis JSON
            
        Returns:
            Dict: Normalized metrics
        """
        metrics = {}
        
        # Handle speech metrics
        if "speech_metrics" in analysis_data:
            speech = analysis_data["speech_metrics"]
            metrics.update({
                "wpm": speech.get("words_per_minute", 0),
                "filler_rate": speech.get("filler_word_rate", 0),
                "long_pause_count": speech.get("long_pause_count", 0),
                "total_words": speech.get("total_words", 0)
            })
        
        # Handle facial metrics
        if "facial_metrics" in analysis_data:
            facial = analysis_data["facial_metrics"]
            metrics.update({
                "eye_contact": facial.get("eye_contact_score", 0),
                "face_stability": facial.get("face_orientation_stability", 0),
                "smile_frequency": facial.get("smile_frequency", 0),
                "head_movement": facial.get("head_movement_variance", 0)
            })
        
        # Handle overall confidence
        metrics["overall_confidence"] = analysis_data.get("overall_confidence", 0)
        
        # Handle specific filler words if available
        if "filler_words" in analysis_data:
            metrics["filler_instances"] = len(analysis_data["filler_words"])
        
        # Handle pauses if available
        if "pauses" in analysis_data:
            metrics["pause_instances"] = len(analysis_data["pauses"])
        
        return metrics
    
    def _identify_strengths(self, metrics: Dict) -> List[str]:
        """
        Identify specific technical interview strengths.
        
        Args:
            metrics (Dict): Normalized metrics
            
        Returns:
            List[str]: Strength descriptions
        """
        strengths = []
        
        # Speech fluency strength
        if metrics.get("wpm", 0) >= 120 and metrics.get("wpm", 0) <= 160:
            strengths.append("Clear technical communication at optimal speaking pace")
        
        # Low filler words strength
        filler_rate = metrics.get("filler_rate", 0)
        if filler_rate <= 2:
            strengths.append("Minimal verbal disfluencies, demonstrating technical confidence")
        
        # Good eye contact strength
        eye_contact = metrics.get("eye_contact", 0)
        if eye_contact >= 75:
            strengths.append("Strong presenter presence with consistent audience engagement")
        
        # Face stability strength
        stability = metrics.get("face_stability", 0)
        if stability >= 80:
            strengths.append("Professional demeanor with controlled body language")
        
        # Technical articulation strength
        if (metrics.get("wpm", 0) >= 100 and 
            metrics.get("filler_rate", 10) <= 5 and
            metrics.get("eye_contact", 0) >= 60):
            strengths.append("Effective technical explanation delivery")
        
        # Return top 3 strengths
        return strengths[:3]
    
    def _identify_improvements(self, metrics: Dict) -> List[str]:
        """
        Identify specific areas for technical interview improvement.
        
        Args:
            metrics (Dict): Normalized metrics
            
        Returns:
            List[str]: Improvement areas
        """
        improvements = []
        
        # Speaking pace issues
        wpm = metrics.get("wpm", 0)
        if wpm < 100:
            improvements.append("Increase technical explanation pace to maintain audience engagement")
        elif wpm > 180:
            improvements.append("Slow down complex technical explanations for better comprehension")
        
        # Filler word issues
        filler_rate = metrics.get("filler_rate", 0)
        if filler_rate > 3:
            improvements.append("Reduce verbal fillers that interrupt technical flow")
        
        # Eye contact issues
        eye_contact = metrics.get("eye_contact", 0)
        if eye_contact < 60:
            improvements.append("Maintain more consistent visual connection with interviewers")
        
        # Head movement issues
        head_movement = metrics.get("head_movement", 0)
        if head_movement > 40:
            improvements.append("Minimize excessive head movement during technical discussions")
        
        # Pause management
        long_pauses = metrics.get("long_pause_count", 0)
        if long_pauses > 3:
            improvements.append("Reduce extended pauses that break technical narrative flow")
        
        # Return top 3 improvements
        return improvements[:3]
    
    def _generate_actionable_tips(self, metrics: Dict, improvements: List[str]) -> List[str]:
        """
        Generate specific, actionable tips for technical interviews.
        
        Args:
            metrics (Dict): Normalized metrics
            improvements (List[str]): Identified improvement areas
            
        Returns:
            List[str]: Actionable tips
        """
        tips = []
        
        # Speaking pace tips
        wpm = metrics.get("wpm", 0)
        if wpm < 100:
            tips.append("Practice technical explanations with timer: aim for 120-140 WPM")
        elif wpm > 180:
            tips.append("Record yourself explaining algorithms, then slow down by 20%")
        
        # Filler word reduction tips
        filler_rate = metrics.get("filler_rate", 0)
        if filler_rate > 2:
            tips.append("Replace 'um' with technical transitions: 'In this approach...' or 'The key insight is...'")
        
        # Eye contact tips
        eye_contact = metrics.get("eye_contact", 0)
        if eye_contact < 70:
            tips.append("Practice 5-second eye contact intervals while explaining technical concepts")
        
        # Pause management tips
        if metrics.get("long_pause_count", 0) > 2:
            tips.append("Use structured thinking phrases: 'Let me break this down into three parts...'")
        
        # General technical communication tips
        tips.extend([
            "Prepare 3-5 key technical phrases for common algorithm explanations",
            "Practice whiteboard coding while maintaining steady eye contact",
            "Record mock technical interviews focusing on one improvement area at a time"
        ])
        
        # Head movement tips
        if metrics.get("head_movement", 0) > 30:
            tips.append("Anchor your speaking position 2 inches behind your natural stance")
        
        return tips[:5]  # Return top 5 most relevant tips
    
    def _calculate_readiness_score(self, metrics: Dict) -> int:
        """
        Calculate technical interview readiness score (0-100).
        
        Args:
            metrics (Dict): Normalized metrics
            
        Returns:
            int: Readiness score
        """
        score = 0
        
        # Speech fluency (25% weight)
        wpm = metrics.get("wpm", 0)
        if 120 <= wpm <= 160:
            score += 25
        elif 100 <= wpm < 120 or 160 < wpm <= 180:
            score += 18
        else:
            score += max(0, 25 - abs(wpm - 140) * 0.3)
        
        # Filler word control (20% weight)
        filler_rate = metrics.get("filler_rate", 10)
        if filler_rate <= 1:
            score += 20
        elif filler_rate <= 3:
            score += 15
        elif filler_rate <= 5:
            score += 10
        else:
            score += max(0, 20 - filler_rate * 2)
        
        # Eye contact (20% weight)
        eye_contact = metrics.get("eye_contact", 0)
        score += (eye_contact / 100) * 20
        
        # Face stability (15% weight)
        stability = metrics.get("face_stability", 0)
        score += (stability / 100) * 15
        
        # Pause management (10% weight)
        long_pauses = metrics.get("long_pause_count", 10)
        if long_pauses == 0:
            score += 10
        elif long_pauses <= 2:
            score += 7
        elif long_pauses <= 4:
            score += 4
        else:
            score += max(0, 10 - long_pauses * 1.5)
        
        # Smile/natural behavior (10% weight)
        smile_freq = metrics.get("smile_frequency", 0)
        if 0.5 <= smile_freq <= 2.5:
            score += 10
        elif 0.1 <= smile_freq < 0.5 or 2.5 < smile_freq <= 4:
            score += 7
        else:
            score += 5
        
        return round(max(0, min(100, score)))
    
    def format_feedback(self, feedback: Dict) -> str:
        """
        Format feedback into readable string.
        
        Args:
            feedback (Dict): Generated feedback
            
        Returns:
            str: Formatted feedback
        """
        output = []
        output.append("=" * 60)
        output.append("TECHNICAL INTERVIEW READINESS ASSESSMENT")
        output.append("=" * 60)
        output.append(f"READINESS SCORE: {feedback['readiness_score']}/100")
        output.append("")
        
        # Strengths
        if feedback['strengths']:
            output.append("KEY STRENGTHS:")
            for i, strength in enumerate(feedback['strengths'], 1):
                output.append(f"  {i}. {strength}")
            output.append("")
        
        # Improvement areas
        if feedback['improvement_areas']:
            output.append("AREAS FOR IMPROVEMENT:")
            for i, improvement in enumerate(feedback['improvement_areas'], 1):
                output.append(f"  {i}. {improvement}")
            output.append("")
        
        # Actionable tips
        if feedback['actionable_tips']:
            output.append("ACTIONABLE TIPS:")
            for i, tip in enumerate(feedback['actionable_tips'], 1):
                output.append(f"  {i}. {tip}")
            output.append("")
        
        # Metrics summary
        metrics = feedback['metrics_summary']
        output.append("METRICS SUMMARY:")
        output.append(f"  Speaking Rate: {metrics.get('wpm', 0)} WPM")
        output.append(f"  Filler Words: {metrics.get('filler_rate', 0)}/min")
        output.append(f"  Eye Contact: {metrics.get('eye_contact', 0)}%")
        output.append(f"  Long Pauses: {metrics.get('long_pause_count', 0)}")
        
        output.append("=" * 60)
        
        return "\n".join(output)
    
    def save_feedback(self, feedback: Dict, output_path: str) -> None:
        """
        Save feedback to JSON file.
        
        Args:
            feedback (Dict): Generated feedback
            output_path (str): Output file path
        """
        with open(output_path, 'w') as f:
            json.dump(feedback, f, indent=2)


# Convenience function
def generate_technical_feedback(analysis_json: Dict, output_file: str = None) -> Dict:
    """
    Generate technical interview feedback from analysis JSON.
    
    Args:
        analysis_json (Dict): Analysis data JSON
        output_file (str, optional): Output file path
        
    Returns:
        Dict: Generated feedback
    """
    feedback_generator = TechnicalInterviewFeedback()
    feedback = feedback_generator.generate_feedback(analysis_json)
    
    # Print formatted feedback
    formatted_output = feedback_generator.format_feedback(feedback)
    print(formatted_output)
    
    # Save to file if requested
    if output_file:
        feedback_generator.save_feedback(feedback, output_file)
        print(f"\nDetailed feedback saved to: {output_file}")
    
    return feedback


# Example usage
if __name__ == "__main__":
    # Sample analysis data
    sample_analysis = {
        "overall_confidence": 72.5,
        "speech_metrics": {
            "words_per_minute": 135,
            "total_words": 280,
            "filler_word_rate": 2.8,
            "long_pause_count": 3,
            "average_pause_duration": 1.8
        },
        "facial_metrics": {
            "eye_contact_score": 68,
            "face_orientation_stability": 75,
            "smile_frequency": 1.2,
            "head_movement_variance": 32
        },
        "filler_words": [
            {"word": "um", "timestamp": 15.2},
            {"word": "uh", "timestamp": 28.7},
            {"word": "like", "timestamp": 45.3}
        ],
        "pauses": [
            {"duration": 2.1, "start_time": 30.5},
            {"duration": 2.8, "start_time": 67.2},
            {"duration": 3.2, "start_time": 95.8}
        ]
    }
    
    # Generate feedback
    feedback = generate_technical_feedback(sample_analysis, "technical_feedback.json")