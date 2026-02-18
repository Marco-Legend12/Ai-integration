"""
Example usage of the FacialAnalyzer module.
"""

from facial_analyzer import FacialAnalyzer

def main():
    # Example 1: Basic usage
    print("Example 1: Basic Facial Analysis")
    analyzer = FacialAnalyzer(frame_sample_rate=3)  # Process every 3rd frame
    
    # Replace with your video file path
    video_file = "interview_video.mp4"
    
    try:
        results = analyzer.analyze_video(video_file)
        analyzer.print_results(results)
    except FileNotFoundError:
        print(f"Video file '{video_file}' not found. Please provide a valid video file.")
        return
    except Exception as e:
        print(f"Analysis failed: {e}")
        return
    
    # Example 2: Using convenience function
    print("\nExample 2: Convenience Function")
    try:
        from facial_analyzer import analyze_facial_video
        results = analyze_facial_video(video_file, "facial_results.json")
    except Exception as e:
        print(f"Convenience function failed: {e}")
    
    # Example 3: Custom analysis with different parameters
    print("\nExample 3: Custom Analysis")
    try:
        # More frequent frame sampling for higher accuracy
        custom_analyzer = FacialAnalyzer(frame_sample_rate=2)
        results = custom_analyzer.analyze_video(video_file)
        
        print(f"\nCustom Analysis Results:")
        print(f"Higher frame sampling rate: {custom_analyzer.frame_sample_rate}")
        print(f"Confidence Score: {results['confidence_score']}/100")
        
    except Exception as e:
        print(f"Custom analysis failed: {e}")

if __name__ == "__main__":
    main()