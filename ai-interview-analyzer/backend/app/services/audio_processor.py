import whisper
import librosa
import numpy as np
from typing import List, Dict, Tuple
from app.core.config import settings
from app.models.schemas import FillerWordInstance


class AudioProcessor:
    def __init__(self):
        """Initialize Whisper model for speech recognition"""
        self.model = whisper.load_model(settings.WHISPER_MODEL)
        self.filler_words = ['uh', 'umm', 'um', 'er', 'like', 'you know', 'basically', 'literally', 'actually']
    
    def extract_audio_from_video(self, video_path: str) -> str:
        """Extract audio from video file and save as WAV"""
        import subprocess
        import os
        
        # Generate audio file path
        audio_path = video_path.replace('.mp4', '.wav').replace('.mov', '.wav')
        
        # Use ffmpeg to extract audio
        cmd = [
            'ffmpeg',
            '-i', video_path,
            '-vn',  # Disable video
            '-acodec', 'pcm_s16le',  # PCM 16-bit little endian
            '-ar', '16000',  # Sample rate 16kHz
            '-ac', '1',  # Mono channel
            audio_path,
            '-y'  # Overwrite output files
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return audio_path
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to extract audio: {e}")
    
    def transcribe_audio(self, audio_path: str) -> Dict:
        """Transcribe audio to text using Whisper"""
        result = self.model.transcribe(audio_path, word_timestamps=True)
        return result
    
    def calculate_wpm(self, transcript: Dict, duration: float) -> Tuple[int, int]:
        """Calculate words per minute and total words"""
        # Count words in transcript
        text = transcript['text'].strip()
        words = text.split()
        total_words = len(words)
        
        # Calculate WPM
        duration_minutes = duration / 60.0
        if duration_minutes > 0:
            wpm = int(total_words / duration_minutes)
        else:
            wpm = 0
            
        return wpm, total_words
    
    def detect_filler_words(self, transcript: Dict) -> List[FillerWordInstance]:
        """Detect filler words in transcript with timestamps"""
        filler_instances = []
        
        if 'segments' not in transcript:
            return filler_instances
            
        for segment in transcript['segments']:
            if 'words' not in segment:
                continue
                
            for word_info in segment['words']:
                word_text = word_info['word'].lower().strip()
                
                # Check for filler words (exact match or partial)
                for filler in self.filler_words:
                    if filler in word_text:
                        filler_instance = FillerWordInstance(
                            word=filler,
                            timestamp=word_info['start'],
                            duration=word_info['end'] - word_info['start']
                        )
                        filler_instances.append(filler_instance)
                        break
                        
        return filler_instances
    
    def detect_pauses(self, transcript: Dict, min_pause_duration: float = 2.0) -> List[Dict]:
        """Detect pauses longer than specified duration"""
        pauses = []
        
        if 'segments' not in transcript:
            return pauses
            
        segments = transcript['segments']
        
        for i in range(len(segments) - 1):
            current_segment = segments[i]
            next_segment = segments[i + 1]
            
            # Calculate gap between segments
            gap_duration = next_segment['start'] - current_segment['end']
            
            if gap_duration >= min_pause_duration:
                pause = {
                    'start_time': current_segment['end'],
                    'end_time': next_segment['start'],
                    'duration': gap_duration
                }
                pauses.append(pause)
                
        return pauses
    
    def analyze_speech_patterns(self, video_path: str) -> Dict:
        """Complete audio analysis pipeline"""
        # Extract audio
        audio_path = self.extract_audio_from_video(video_path)
        
        # Get video duration using librosa
        y, sr = librosa.load(audio_path)
        duration = len(y) / sr
        
        # Transcribe audio
        transcript = self.transcribe_audio(audio_path)
        
        # Calculate WPM and word count
        wpm, total_words = self.calculate_wpm(transcript, duration)
        
        # Detect filler words
        filler_words = self.detect_filler_words(transcript)
        filler_word_count = len(filler_words)
        filler_word_rate = filler_word_count / (duration / 60.0) if duration > 0 else 0
        
        # Detect pauses
        pauses = self.detect_pauses(transcript)
        long_pauses = [p for p in pauses if p['duration'] >= 2.0]
        average_pause_duration = np.mean([p['duration'] for p in pauses]) if pauses else 0
        
        # Clean up temporary audio file
        import os
        try:
            os.remove(audio_path)
        except:
            pass
        
        return {
            'transcript': transcript['text'],
            'words_per_minute': wpm,
            'total_words': total_words,
            'filler_words': filler_words,
            'filler_word_count': filler_word_count,
            'filler_word_rate': round(filler_word_rate, 2),
            'pauses': pauses,
            'long_pause_count': len(long_pauses),
            'average_pause_duration': round(average_pause_duration, 2),
            'duration': duration
        }