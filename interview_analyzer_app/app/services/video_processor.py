import cv2
import numpy as np
from typing import Dict


class VideoProcessor:
    """Handles facial analysis and computer vision processing"""
    
    def __init__(self):
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        self.frame_skip = 5  # Process every 5th frame for performance
    
    def analyze_facial_metrics(self, video_path: str) -> Dict:
        """Complete facial analysis pipeline"""
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise Exception("Could not open video file")
        
        frame_count = 0
        total_frames = 0
        eye_contact_frames = 0
        head_positions_x = []
        head_positions_y = []
        face_sizes = []
        smile_count = 0
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                frame_count += 1
                if frame_count % self.frame_skip != 0:
                    continue
                
                total_frames += 1
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                height, width = frame.shape[:2]
                
                # Detect faces
                faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
                
                if len(faces) > 0:
                    # Use largest face
                    face = max(faces, key=lambda rect: rect[2] * rect[3])
                    x, y, w, h = face
                    
                    # Eye contact analysis
                    if self._has_eye_contact(face, width):
                        eye_contact_frames += 1
                    
                    # Track head position
                    center_x = x + w // 2
                    center_y = y + h // 2
                    head_positions_x.append(center_x)
                    head_positions_y.append(center_y)
                    face_sizes.append((w, h))
                    
                    # Smile detection
                    if self._detect_smile(gray, x, y, w, h):
                        smile_count += 1
        
        finally:
            cap.release()
        
        # Calculate final metrics
        return self._calculate_metrics(
            total_frames, eye_contact_frames, 
            head_positions_x, head_positions_y, 
            smile_count, frame_count
        )
    
    def _has_eye_contact(self, face_rect, frame_width: int) -> bool:
        """Check if face has eye contact (centered horizontally)"""
        x, _, w, _ = face_rect
        face_center_x = x + w // 2
        frame_center_x = frame_width // 2
        tolerance = frame_width * 0.1  # 10% tolerance
        return abs(face_center_x - frame_center_x) < tolerance
    
    def _detect_smile(self, gray_frame, x: int, y: int, w: int, h: int) -> bool:
        """Simple smile detection based on mouth region"""
        # Define mouth region
        mouth_y = y + int(h * 0.65)
        mouth_h = int(h * 0.35)
        mouth_region = gray_frame[mouth_y:y+h, x:x+w]
        
        if mouth_region.size == 0:
            return False
        
        # Simple brightness-based detection
        mean_brightness = np.mean(mouth_region)
        std_brightness = np.std(mouth_region)
        
        return 80 <= mean_brightness <= 180 and std_brightness > 25
    
    def _calculate_metrics(self, total_frames: int, eye_contact_frames: int,
                          head_positions_x: list, head_positions_y: list,
                          smile_count: int, processed_frames: int) -> Dict:
        """Calculate final facial metrics"""
        if total_frames == 0:
            return {
                'eye_contact_score': 0,
                'face_orientation_stability': 0,
                'smile_frequency': 0,
                'head_movement_variance': 0
            }
        
        # Eye contact score
        eye_contact_score = (eye_contact_frames / total_frames) * 100
        
        # Head movement variance
        if len(head_positions_x) > 1:
            movement_x = np.std(np.diff(head_positions_x)) if len(head_positions_x) > 1 else 0
            movement_y = np.std(np.diff(head_positions_y)) if len(head_positions_y) > 1 else 0
            head_movement_variance = (movement_x + movement_y) / 2
        else:
            head_movement_variance = 0
        
        # Face stability (inverse of movement)
        face_stability = max(0, 100 - head_movement_variance * 2)
        
        # Smile frequency (normalized to per minute)
        smile_frequency = smile_count / (processed_frames / 30) * 60  # Assuming 30 fps
        
        return {
            'eye_contact_score': round(eye_contact_score, 1),
            'face_orientation_stability': round(face_stability, 1),
            'smile_frequency': round(smile_frequency, 2),
            'head_movement_variance': round(head_movement_variance, 2)
        }