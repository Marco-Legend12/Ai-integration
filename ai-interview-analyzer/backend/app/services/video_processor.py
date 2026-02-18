import cv2
import numpy as np
from typing import List, Dict, Tuple
import math


class VideoProcessor:
    def __init__(self):
        """Initialize OpenCV face detector and facial landmark predictor"""
        # Load pre-trained face detector
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Initialize variables for tracking
        self.frontal_face_frames = 0
        self.total_frames = 0
        self.head_positions = []
        self.smile_frames = 0
        self.eye_contact_frames = 0
    
    def detect_face_orientation(self, landmarks) -> Dict[str, float]:
        """Calculate face orientation angles from facial landmarks"""
        if len(landmarks) < 6:
            return {'pitch': 0, 'yaw': 0, 'roll': 0}
        
        # Simplified orientation calculation using key points
        # In a production system, you'd use more sophisticated 3D face modeling
        
        left_eye = landmarks[36]  # Left eye outer corner
        right_eye = landmarks[45]  # Right eye outer corner
        nose_tip = landmarks[30]   # Nose tip
        chin = landmarks[8]        # Chin
        
        # Calculate yaw (left-right rotation)
        eye_vector = np.array([right_eye[0] - left_eye[0], right_eye[1] - left_eye[1]])
        yaw = math.degrees(math.atan2(eye_vector[1], eye_vector[0])) - 90
        
        # Calculate pitch (up-down rotation)  
        vertical_distance = nose_tip[1] - chin[1]
        horizontal_distance = abs(right_eye[0] - left_eye[0])
        if horizontal_distance != 0:
            pitch = math.degrees(math.atan(vertical_distance / horizontal_distance))
        else:
            pitch = 0
            
        # Roll is simplified (assumed minimal in interview context)
        roll = 0
        
        return {
            'pitch': round(pitch, 2),
            'yaw': round(yaw, 2), 
            'roll': round(roll, 2)
        }
    
    def detect_smile(self, landmarks) -> bool:
        """Detect smile using mouth landmark positions"""
        if len(landmarks) < 68:
            return False
            
        # Mouth corners
        mouth_left = landmarks[48]
        mouth_right = landmarks[54]
        
        # Mouth height (top to bottom)
        mouth_top = landmarks[51]
        mouth_bottom = landmarks[57]
        
        # Calculate mouth width and height
        mouth_width = np.linalg.norm(np.array(mouth_right) - np.array(mouth_left))
        mouth_height = np.linalg.norm(np.array(mouth_bottom) - np.array(mouth_top))
        
        # Smile ratio (height/width) - higher ratio indicates smile
        if mouth_width > 0:
            smile_ratio = mouth_height / mouth_width
            return smile_ratio > 0.3  # Threshold for smile detection
        return False
    
    def calculate_eye_contact(self, face_rect, frame_width: int) -> bool:
        """Calculate if person is making eye contact (looking at camera)"""
        face_center_x = face_rect[0] + face_rect[2] // 2
        frame_center_x = frame_width // 2
        
        # Eye contact if face is centered horizontally
        center_threshold = frame_width * 0.1  # 10% of frame width tolerance
        return abs(face_center_x - frame_center_x) < center_threshold
    
    def analyze_facial_metrics(self, video_path: str) -> Dict:
        """Complete facial analysis pipeline"""
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise Exception("Could not open video file")
        
        frame_count = 0
        frontal_angles = []
        yaw_angles = []
        pitch_angles = []
        roll_angles = []
        smile_count = 0
        eye_contact_count = 0
        head_positions_x = []
        head_positions_y = []
        
        # Process every 5th frame for efficiency
        frame_skip = 5
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
                
            frame_count += 1
            
            # Skip frames for performance
            if frame_count % frame_skip != 0:
                continue
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            height, width = frame.shape[:2]
            
            # Detect faces
            faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
            
            if len(faces) > 0:
                # Use the largest face detected
                face = max(faces, key=lambda rect: rect[2] * rect[3])
                x, y, w, h = face
                
                # Simple landmark approximation (in real system, use dlib or mediapipe)
                # For demo purposes, we'll estimate landmarks based on face rectangle
                landmarks = self.estimate_landmarks(x, y, w, h)
                
                # Analyze facial metrics
                orientation = self.detect_face_orientation(landmarks)
                is_smiling = self.detect_smile(landmarks)
                has_eye_contact = self.calculate_eye_contact(face, width)
                
                # Track metrics
                frontal_angles.append(abs(orientation['yaw']))
                yaw_angles.append(orientation['yaw'])
                pitch_angles.append(orientation['pitch'])
                roll_angles.append(orientation['roll'])
                
                if is_smiling:
                    smile_count += 1
                    
                if has_eye_contact:
                    eye_contact_count += 1
                
                # Track head position for movement analysis
                head_positions_x.append(x + w//2)
                head_positions_y.append(y + h//2)
        
        cap.release()
        
        # Calculate final metrics
        total_processed_frames = len(frontal_angles)
        
        if total_processed_frames == 0:
            return {
                'eye_contact_score': 0,
                'face_orientation_stability': 0,
                'smile_frequency': 0,
                'head_movement_variance': 0,
                'confidence_indicators': []
            }
        
        # Eye contact score (percentage of frames with eye contact)
        eye_contact_score = (eye_contact_count / total_processed_frames) * 100
        
        # Face orientation stability (lower variance = more stable)
        yaw_variance = np.var(yaw_angles) if yaw_angles else 0
        pitch_variance = np.var(pitch_angles) if pitch_angles else 0
        orientation_stability = max(0, 100 - (yaw_variance + pitch_variance) * 0.5)
        
        # Smile frequency (smiles per processed frame)
        smile_frequency = smile_count / total_processed_frames * (30 / frame_skip)  # Normalize to per minute
        
        # Head movement variance (standard deviation of position changes)
        if len(head_positions_x) > 1:
            head_movement_x = np.std(np.diff(head_positions_x)) if len(head_positions_x) > 1 else 0
            head_movement_y = np.std(np.diff(head_positions_y)) if len(head_positions_y) > 1 else 0
            head_movement_variance = (head_movement_x + head_movement_y) / 2
        else:
            head_movement_variance = 0
        
        # Confidence indicators
        indicators = []
        if eye_contact_score > 70:
            indicators.append("Good eye contact maintained")
        if orientation_stability > 80:
            indicators.append("Stable head positioning")
        if 0.5 <= smile_frequency <= 2.0:
            indicators.append("Natural smiling behavior")
        if head_movement_variance < 20:
            indicators.append("Controlled body language")
        
        return {
            'eye_contact_score': round(eye_contact_score, 1),
            'face_orientation_stability': round(orientation_stability, 1),
            'smile_frequency': round(smile_frequency, 2),
            'head_movement_variance': round(head_movement_variance, 2),
            'confidence_indicators': indicators
        }
    
    def estimate_landmarks(self, x: int, y: int, w: int, h: int) -> List[Tuple[int, int]]:
        """Estimate facial landmarks from face rectangle (simplified)"""
        # This is a simplified estimation - in production use dlib or MediaPipe
        landmarks = []
        
        # Approximate key facial points
        center_x = x + w // 2
        center_y = y + h // 2
        
        # Eye positions (approximate)
        eye_y = y + h // 3
        landmarks.extend([
            (center_x - w//4, eye_y),  # Left eye
            (center_x + w//4, eye_y),  # Right eye
        ])
        
        # Nose tip
        landmarks.append((center_x, y + h//2))
        
        # Mouth corners and center
        mouth_y = y + 2*h//3
        landmarks.extend([
            (center_x - w//6, mouth_y),  # Left mouth corner
            (center_x, mouth_y),         # Mouth center
            (center_x + w//6, mouth_y),  # Right mouth corner
        ])
        
        return landmarks