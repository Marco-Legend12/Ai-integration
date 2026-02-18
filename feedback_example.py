"""
Example usage of TechnicalInterviewFeedback module.
"""

from technical_feedback import TechnicalInterviewFeedback, generate_technical_feedback
import json

def main():
    # Example 1: Using the class directly
    print("Example 1: Class-based usage")
    feedback_gen = TechnicalInterviewFeedback()
    
    # Sample technical interview analysis data
    analysis_data = {
        "overall_confidence": 68.5,
        "speech_metrics": {
            "words_per_minute": 115,
            "total_words": 320,
            "filler_word_rate": 4.2,
            "long_pause_count": 5,
            "average_pause_duration": 2.3
        },
        "facial_metrics": {
            "eye_contact_score": 58,
            "face_orientation_stability": 82,
            "smile_frequency": 0.8,
            "head_movement_variance": 45
        }
    }
    
    # Generate feedback
    feedback = feedback_gen.generate_feedback(analysis_data)
    
    # Display formatted feedback
    formatted = feedback_gen.format_feedback(feedback)
    print(formatted)
    
    # Example 2: Using convenience function with JSON file
    print("\nExample 2: From JSON analysis file")
    try:
        # If you have an analysis JSON file
        # with open('analysis_results.json', 'r') as f:
        #     analysis_json = json.load(f)
        # feedback = generate_technical_feedback(analysis_json, "detailed_feedback.json")
        
        # Using sample data for demonstration
        feedback = generate_technical_feedback(analysis_data, "tech_feedback.json")
        
    except Exception as e:
        print(f"Could not process analysis file: {e}")
    
    # Example 3: Custom analysis for different skill levels
    print("\nExample 3: Advanced candidate analysis")
    advanced_candidate = {
        "overall_confidence": 85.2,
        "speech_metrics": {
            "words_per_minute": 152,
            "total_words": 450,
            "filler_word_rate": 0.8,
            "long_pause_count": 1,
            "average_pause_duration": 1.2
        },
        "facial_metrics": {
            "eye_contact_score": 85,
            "face_orientation_stability": 91,
            "smile_frequency": 1.5,
            "head_movement_variance": 18
        }
    }
    
    feedback = generate_technical_feedback(advanced_candidate)
    
    print("\nNote: All examples show immediate actionable improvements for")
    print("technical interview performance optimization.")

if __name__ == "__main__":
    main()