import uuid
import os
import subprocess
from typing import Dict
import whisper
import librosa
import numpy as np


class AudioProcessor:
    """Handles audio extraction and speech analysis"""
    
    def __init__(self, model_size: str = "base"):
        self.model = whisper.load_model(model_size)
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
    
    def analyze_speech(self, video_path: str) -> Dict:
        """Complete speech analysis pipeline"""
        # Extract audio
        audio_path = self.extract_audio(video_path)
        
        try:
            # Get duration
            y, sr = librosa.load(audio_path)
            duration = len(y) / sr
            
            # Transcribe
            transcript = self.model.transcribe(audio_path, word_timestamps=True)
            
            # Calculate metrics
            wpm, total_words = self._calculate_wpm(transcript, duration)
            filler_words = self._detect_filler_words(transcript)
            pauses = self._detect_pauses(transcript)
            
            # Clean up
            os.remove(audio_path)
            
            return {
                'transcript': transcript['text'],
                'words_per_minute': wpm,
                'total_words': total_words,
                'filler_words': filler_words,
                'filler_word_count': len(filler_words),
                'filler_word_rate': len(filler_words) / (duration / 60.0) if duration > 0 else 0,
                'pauses': pauses,
                'long_pause_count': len([p for p in pauses if p['duration'] >= 2.0]),
                'average_pause_duration': np.mean([p['duration'] for p in pauses]) if pauses else 0,
                'duration': duration
            }
        except Exception as e:
            # Clean up on error
            if os.path.exists(audio_path):
                os.remove(audio_path)
            raise e
    
    def _calculate_wpm(self, transcript: Dict, duration: float) -> tuple:
        """Calculate words per minute"""
        text = transcript['text'].strip()
        words = text.split()
        total_words = len(words)
        wpm = int(total_words / (duration / 60.0)) if duration > 0 else 0
        return wpm, total_words
    
    def _detect_filler_words(self, transcript: Dict) -> list:
        """Detect filler words with timestamps"""
        filler_instances = []
        
        if 'segments' not in transcript:
            return filler_instances
            
        for segment in transcript['segments']:
            if 'words' not in segment:
                continue
                
            for word_info in segment['words']:
                word_text = word_info['word'].lower().strip()
                for filler in self.filler_words:
                    if filler in word_text:
                        filler_instances.append({
                            'word': filler,
                            'timestamp': word_info['start'],
                            'duration': word_info['end'] - word_info['start']
                        })
                        break
        return filler_instances
    
    def _detect_pauses(self, transcript: Dict, min_pause: float = 2.0) -> list:
        """Detect pauses longer than specified duration"""
        pauses = []
        
        if 'segments' not in transcript:
            return pauses
            
        segments = transcript['segments']
        
        for i in range(len(segments) - 1):
            current_end = segments[i]['end']
            next_start = segments[i + 1]['start']
            gap = next_start - current_end
            
            if gap >= min_pause:
                pauses.append({
                    'start_time': current_end,
                    'end_time': next_start,
                    'duration': gap
                })
                
        return pauses