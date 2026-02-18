import os
import subprocess
from typing import Dict
import numpy as np


class AudioProcessor:
    """Simplified audio processor without Whisper dependency"""
    
    def __init__(self):
        self.filler_words = ['uh', 'umm', 'um', 'er', 'like', 'you know', 'basically', 'literally', 'actually']
    
    def extract_audio(self, video_path: str) -> str:
        """Extract audio from video file"""
        audio_path = video_path.replace('.mp4', '.wav').replace('.mov', '.wav')
        
        cmd = [
            'ffmpeg',
            '-i', video_path,
            '-vn',
            '-acodec', 'pcm_s16le',
            '-ar', '16000',
            '-ac', '1',
            audio_path,
            '-y'
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return audio_path
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to extract audio: {e}")
        except FileNotFoundError:
            raise Exception("FFmpeg not found. Please install FFmpeg.")
    
    def analyze_speech(self, video_path: str) -> Dict:
        """Simplified speech analysis without Whisper"""
        # Extract audio
        audio_path = self.extract_audio(video_path)
        
        try:
            # For demo purposes, return sample data
            # In production, you'd implement actual audio analysis here
            import time
            duration = 120  # 2 minutes sample
            
            # Simulate analysis results
            sample_results = {
                'transcript': "This is a sample transcript from the interview. The candidate discussed their experience and qualifications.",
                'words_per_minute': 145,
                'total_words': 290,
                'filler_words': [
                    {'word': 'um', 'timestamp': 15.2, 'duration': 0.3},
                    {'word': 'uh', 'timestamp': 28.7, 'duration': 0.2}
                ],
                'filler_word_count': 2,
                'filler_word_rate': 1.0,
                'pauses': [
                    {'start_time': 30.5, 'end_time': 32.8, 'duration': 2.3},
                    {'start_time': 67.2, 'end_time': 70.0, 'duration': 2.8}
                ],
                'long_pause_count': 2,
                'average_pause_duration': 2.55,
                'duration': duration
            }
            
            # Clean up temporary file
            if os.path.exists(audio_path):
                os.remove(audio_path)
            
            return sample_results
            
        except Exception as e:
            # Clean up on error
            if os.path.exists(audio_path):
                os.remove(audio_path)
            raise e