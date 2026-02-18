"""
Example usage of the SpeechAnalyzer module.
"""

from speech_analyzer import SpeechAnalyzer

def main():
    # Example 1: Basic usage
    print("Example 1: Basic Analysis")
    analyzer = SpeechAnalyzer(model_size="base")
    
    # Replace with your audio file path
    audio_file = "sample_interview.mp3"
    
    try:
        results = analyzer.analyze_audio(audio_file)
        analyzer.print_results(results)
    except FileNotFoundError:
        print(f"Audio file '{audio_file}' not found. Please provide a valid audio file.")
        return
    except Exception as e:
        print(f"Analysis failed: {e}")
        return
    
    # Example 2: Using convenience function
    print("\nExample 2: Convenience Function")
    try:
        from speech_analyzer import analyze_speech_file
        results = analyze_speech_file(audio_file, "analysis_results.json")
    except Exception as e:
        print(f"Convenience function failed: {e}")

if __name__ == "__main__":
    main()