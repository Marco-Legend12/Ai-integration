import whisper
import json
import os
from typing import Dict, List, Tuple


class SpeechAnalyzer:
    """
    Production-ready speech analysis module using OpenAI Whisper.
    Analyzes audio files for speech metrics, filler words, and pauses.
    """
    
    def __init__(self, model_size: str = "base"):
        """
        Initialize the speech analyzer with specified Whisper model.
        
        Args:
            model_size (str): Whisper model size ('tiny', 'base', 'small', 'medium', 'large')
        """
        self.model = whisper.load_model(model_size)
        self.filler_words = ['uh', 'umm', 'um', 'er', 'like', 'you know', 'basically', 'literally', 'actually']
    
    def analyze_audio(self, audio_path: str) -> Dict:
        """
        Main method to analyze audio file and return structured results.
        
        Args:
            audio_path (str): Path to the audio file
            
        Returns:
            Dict: Structured analysis results
            
        Raises:
            FileNotFoundError: If audio file doesn't exist
            Exception: For other processing errors
        """
        # Validate input file
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        try:
            # Step 1: Transcribe audio with word-level timestamps
            transcription = self._transcribe_audio(audio_path)
            
            # Step 2: Calculate speech metrics
            total_words, wpm = self._calculate_speech_metrics(transcription, audio_path)
            
            # Step 3: Detect filler words
            filler_count, filler_percentage = self._detect_filler_words(transcription)
            
            # Step 4: Detect long pauses
            long_pause_count = self._detect_pauses(transcription)
            
            # Step 5: Compile results
            results = {
                "total_words": total_words,
                "words_per_minute": round(wpm, 1),
                "filler_word_count": filler_count,
                "filler_percentage": round(filler_percentage, 1),
                "long_pauses": long_pause_count
            }
            
            return results
            
        except Exception as e:
            raise Exception(f"Error analyzing audio: {str(e)}")
    
    def _transcribe_audio(self, audio_path: str) -> Dict:
        """
        Transcribe audio file using Whisper with word-level timestamps.
        
        Args:
            audio_path (str): Path to audio file
            
        Returns:
            Dict: Whisper transcription result with word timestamps
        """
        # Load and transcribe audio with word timestamps
        result = self.model.transcribe(
            audio_path, 
            word_timestamps=True,  # Enable word-level timing
            task="transcribe"
        )
        return result
    
    def _calculate_speech_metrics(self, transcription: Dict, audio_path: str) -> Tuple[int, float]:
        """
        Calculate total words and words per minute.
        
        Args:
            transcription (Dict): Whisper transcription result
            audio_path (str): Path to audio file (for duration calculation)
            
        Returns:
            Tuple[int, float]: (total_words, words_per_minute)
        """
        # Extract text and count words
        text = transcription['text'].strip()
        words = text.split()
        total_words = len(words)
        
        # Calculate audio duration using Whisper's segments
        if transcription.get('segments'):
            duration = transcription['segments'][-1]['end']  # Last segment end time
        else:
            duration = 0
        
        # Calculate words per minute
        duration_minutes = duration / 60.0 if duration > 0 else 1
        wpm = total_words / duration_minutes if duration > 0 else 0
        
        return total_words, wpm
    
    def _detect_filler_words(self, transcription: Dict) -> Tuple[int, float]:
        """
        Detect and count filler words in transcription.
        
        Args:
            transcription (Dict): Whisper transcription with word timestamps
            
        Returns:
            Tuple[int, float]: (filler_count, filler_percentage)
        """
        filler_count = 0
        total_words = 0
        
        # Process each segment's words
        if 'segments' in transcription:
            for segment in transcription['segments']:
                if 'words' in segment:
                    for word_info in segment['words']:
                        word_text = word_info['word'].lower().strip()
                        total_words += 1
                        
                        # Check if word matches any filler word
                        for filler in self.filler_words:
                            if filler in word_text:
                                filler_count += 1
                                break  # Count each word only once
        
        # Calculate percentage
        filler_percentage = (filler_count / total_words * 100) if total_words > 0 else 0
        
        return filler_count, filler_percentage
    
    def _detect_pauses(self, transcription: Dict, min_pause_duration: float = 2.0) -> int:
        """
        Detect pauses longer than specified duration between speech segments.
        
        Args:
            transcription (Dict): Whisper transcription with segments
            min_pause_duration (float): Minimum pause duration in seconds (default: 2.0)
            
        Returns:
            int: Count of long pauses detected
        """
        long_pause_count = 0
        
        if 'segments' not in transcription or len(transcription['segments']) < 2:
            return 0
        
        segments = transcription['segments']
        
        # Compare end time of current segment with start time of next segment
        for i in range(len(segments) - 1):
            current_segment = segments[i]
            next_segment = segments[i + 1]
            
            # Calculate gap between segments
            gap_duration = next_segment['start'] - current_segment['end']
            
            # Count if gap exceeds minimum pause duration
            if gap_duration >= min_pause_duration:
                long_pause_count += 1
        
        return long_pause_count
    
    def save_results(self, results: Dict, output_path: str) -> None:
        """
        Save analysis results to JSON file.
        
        Args:
            results (Dict): Analysis results dictionary
            output_path (str): Path to save JSON file
        """
        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2)
    
    def print_results(self, results: Dict) -> None:
        """
        Print formatted analysis results.
        
        Args:
            results (Dict): Analysis results dictionary
        """
        print("\n" + "="*50)
        print("SPEECH ANALYSIS RESULTS")
        print("="*50)
        print(f"Total Words: {results['total_words']}")
        print(f"Words Per Minute: {results['words_per_minute']}")
        print(f"Filler Words: {results['filler_word_count']}")
        print(f"Filler Percentage: {results['filler_percentage']}%")
        print(f"Long Pauses (>2s): {results['long_pauses']}")
        print("="*50)


# Example usage function
def analyze_speech_file(audio_file_path: str, output_file: str = None) -> Dict:
    """
    Convenience function to analyze speech file with default settings.
    
    Args:
        audio_file_path (str): Path to audio file
        output_file (str, optional): Path to save results JSON
        
    Returns:
        Dict: Analysis results
    """
    # Initialize analyzer
    analyzer = SpeechAnalyzer(model_size="base")
    
    # Analyze audio
    results = analyzer.analyze_audio(audio_file_path)
    
    # Display results
    analyzer.print_results(results)
    
    # Save to file if requested
    if output_file:
        analyzer.save_results(results, output_file)
        print(f"\nResults saved to: {output_file}")
    
    return results


# Command line interface
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python speech_analyzer.py <audio_file_path> [output_file]")
        print("Example: python speech_analyzer.py interview.mp3 results.json")
        sys.exit(1)
    
    audio_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        analyze_speech_file(audio_path, output_path)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)