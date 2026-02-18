import cv2
import numpy as np
import json
import os
from typing import Dict, List, Tuple
from collections import deque


class FacialAnalyzer:
    """
    Lightweight facial analysis module using OpenCV Haar cascades.
    Analyzes video for facial stability, eye contact, and expressions.
    """
    
    def __init__(self, frame_sample_rate: int = 5):
        """
        Initialize facial analyzer.
        
        Args:
            frame_sample_rate (int): Process every Nth frame for performance
        """
        # Load pre-trained face detector
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # Load eye detector
        self.eye_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_eye.xml'
        )
        
        # Processing parameters
        self.frame_sample_rate = frame_sample_rate
        self.frame_buffer_size = 50  # For variance calculations
        
        # Tracking buffers
        self.face_positions = deque(maxlen=self.frame_buffer_size)
        self.face_sizes = deque(maxlen=self.frame_buffer_size)
        self.head_angles = deque(maxlen=self.frame_buffer_size)
        self.smile_count = 0
        self.eye_contact_frames = 0
        self.total_frames_processed = 0
    
    def analyze_video(self, video_path: str) -> Dict:
        """
        Main method to analyze video file and return structured results.
        
        Args:
            video_path (str): Path to video file
            
        Returns:
            Dict: Structured analysis results
            
        Raises:
            FileNotFoundError: If video file doesn't exist
            Exception: For processing errors
        """
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Video file not found: {video_path}")
        
        try:
            # Open video file
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                raise Exception("Could not open video file")
            
            # Get video properties
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            # Process frames
            frame_count = 0
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                frame_count += 1
                
                # Sample frames for performance
                if frame_count % self.frame_sample_rate != 0:
                    continue
                
                # Analyze current frame
                self._analyze_frame(frame, frame_width, frame_height)
                self.total_frames_processed += 1
            
            cap.release()
            
            # Calculate final metrics
            results = self._calculate_confidence_metrics(
                frame_width, frame_height, fps, total_frames
            )
            
            return results
            
        except Exception as e:
            raise Exception(f"Error analyzing video: {str(e)}")
    
    def _analyze_frame(self, frame: np.ndarray, frame_width: int, frame_height: int) -> None:
        """
        Analyze single frame for facial features.
        
        Args:
            frame (np.ndarray): Video frame
            frame_width (int): Frame width
            frame_height (int): Frame height
        """
        # Convert to grayscale for detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = self.face_cascade.detectMultiScale(
            gray, 
            scaleFactor=1.1, 
            minNeighbors=5, 
            minSize=(30, 30)
        )
        
        if len(faces) == 0:
            return
        
        # Use the largest detected face
        face = max(faces, key=lambda rect: rect[2] * rect[3])
        x, y, w, h = face
        
        # Track face position and size
        center_x = x + w // 2
        center_y = y + h // 2
        self.face_positions.append((center_x, center_y))
        self.face_sizes.append((w, h))
        
        # Estimate face orientation (simplified yaw estimation)
        frame_center_x = frame_width // 2
        offset_from_center = abs(center_x - frame_center_x) / (frame_width / 2)
        yaw_angle = offset_from_center * 45  # Approximate angle in degrees
        self.head_angles.append(yaw_angle)
        
        # Check eye contact (face centered horizontally)
        if abs(center_x - frame_center_x) < frame_width * 0.1:  # 10% tolerance
            self.eye_contact_frames += 1
        
        # Simple smile detection using mouth region brightness
        if self._detect_smile(gray, x, y, w, h):
            self.smile_count += 1
    
    def _detect_smile(self, gray_frame: np.ndarray, x: int, y: int, w: int, h: int) -> bool:
        """
        Simple smile detection based on mouth region analysis.
        
        Args:
            gray_frame (np.ndarray): Grayscale frame
            x, y, w, h (int): Face bounding box coordinates
            
        Returns:
            bool: True if smile detected
        """
        # Define mouth region (bottom third of face)
        mouth_y = y + int(h * 0.65)
        mouth_h = int(h * 0.35)
        mouth_region = gray_frame[mouth_y:y+h, x:x+w]
        
        if mouth_region.size == 0:
            return False
        
        # Simple smile detection: check if mouth region has good contrast
        # This is a lightweight approximation
        mean_brightness = np.mean(mouth_region)
        std_brightness = np.std(mouth_region)
        
        # Smile indicators: moderate brightness with good contrast
        return 80 <= mean_brightness <= 180 and std_brightness > 25
    
    def _calculate_confidence_metrics(self, frame_width: int, frame_height: int, 
                                    fps: float, total_frames: int) -> Dict:
        """
        Calculate final confidence metrics from collected data.
        
        Args:
            frame_width (int): Video frame width
            frame_height (int): Video frame height
            fps (float): Frames per second
            total_frames (int): Total video frames
            
        Returns:
            Dict: Final analysis results
        """
        if len(self.face_positions) == 0:
            return {
                "confidence_score": 0,
                "face_orientation_stability": 0,
                "eye_contact_percentage": 0,
                "head_movement_variance": 0,
                "smile_frequency": 0,
                "detailed_metrics": {
                    "total_frames_processed": 0,
                    "face_detections": 0,
                    "eye_contact_frames": 0,
                    "smile_count": 0
                }
            }
        
        # Calculate face orientation stability (yaw variance)
        yaw_angles = list(self.head_angles)
        orientation_stability = 100 - min(100, np.var(yaw_angles) * 2)
        
        # Calculate eye contact percentage
        eye_contact_percentage = (self.eye_contact_frames / self.total_frames_processed) * 100
        
        # Calculate head movement variance
        positions = list(self.face_positions)
        if len(positions) > 1:
            x_positions = [pos[0] for pos in positions]
            y_positions = [pos[1] for pos in positions]
            movement_variance = np.std(x_positions) + np.std(y_positions)
        else:
            movement_variance = 0
        
        # Calculate smile frequency (smiles per minute)
        video_duration_minutes = (total_frames / fps) / 60
        smile_frequency = self.smile_count / video_duration_minutes if video_duration_minutes > 0 else 0
        
        # Calculate confidence score using weighted system
        confidence_score = self._calculate_confidence_score(
            orientation_stability,
            eye_contact_percentage,
            movement_variance,
            smile_frequency
        )
        
        # Compile results
        results = {
            "confidence_score": round(confidence_score, 1),
            "face_orientation_stability": round(orientation_stability, 1),
            "eye_contact_percentage": round(eye_contact_percentage, 1),
            "head_movement_variance": round(movement_variance, 2),
            "smile_frequency": round(smile_frequency, 2),
            "detailed_metrics": {
                "total_frames_processed": self.total_frames_processed,
                "face_detections": len(self.face_positions),
                "eye_contact_frames": self.eye_contact_frames,
                "smile_count": self.smile_count,
                "video_duration_minutes": round(video_duration_minutes, 2)
            }
        }
        
        return results
    
    def _calculate_confidence_score(self, orientation_stability: float,
                                  eye_contact_percentage: float,
                                  movement_variance: float,
                                  smile_frequency: float) -> float:
        """
        Calculate weighted confidence score (0-100).
        
        Args:
            orientation_stability (float): Face stability score
            eye_contact_percentage (float): Eye contact percentage
            movement_variance (float): Head movement variance
            smile_frequency (float): Smile frequency per minute
            
        Returns:
            float: Confidence score
        """
        score = 0
        
        # Stable head = +20 points
        if orientation_stability >= 80:
            score += 20
        elif orientation_stability >= 60:
            score += 15
        else:
            score += orientation_stability * 0.25
        
        # Good eye contact = +30 points
        if eye_contact_percentage >= 70:
            score += 30
        elif eye_contact_percentage >= 50:
            score += 20
        else:
            score += eye_contact_percentage * 0.43
        
        # Moderate smile frequency = +20 points
        if 0.5 <= smile_frequency <= 3.0:
            score += 20
        elif 0.1 <= smile_frequency < 0.5 or 3.0 < smile_frequency <= 5.0:
            score += 15
        else:
            score += 10
        
        # Excessive movement penalty = -20 points
        if movement_variance > 50:  # High movement threshold
            score -= 20
        elif movement_variance > 30:
            score -= 10
        
        # Ensure score is within bounds
        return max(0, min(100, score))
    
    def save_results(self, results: Dict, output_path: str) -> None:
        """
        Save analysis results to JSON file.
        
        Args:
            results (Dict): Analysis results
            output_path (str): Output file path
        """
        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2)
    
    def print_results(self, results: Dict) -> None:
        """
        Print formatted analysis results.
        
        Args:
            results (Dict): Analysis results
        """
        print("\n" + "="*50)
        print("FACIAL ANALYSIS RESULTS")
        print("="*50)
        print(f"Confidence Score: {results['confidence_score']}/100")
        print(f"Face Orientation Stability: {results['face_orientation_stability']}%")
        print(f"Eye Contact: {results['eye_contact_percentage']}%")
        print(f"Head Movement Variance: {results['head_movement_variance']}")
        print(f"Smile Frequency: {results['smile_frequency']} smiles/minute")
        print("\nDetailed Metrics:")
        metrics = results['detailed_metrics']
        print(f"  Frames Processed: {metrics['total_frames_processed']}")
        print(f"  Face Detections: {metrics['face_detections']}")
        print(f"  Eye Contact Frames: {metrics['eye_contact_frames']}")
        print(f"  Smiles Detected: {metrics['smile_count']}")
        print(f"  Video Duration: {metrics['video_duration_minutes']} minutes")
        print("="*50)


# Convenience function
def analyze_facial_video(video_path: str, output_file: str = None) -> Dict:
    """
    Convenience function to analyze facial video.
    
    Args:
        video_path (str): Path to video file
        output_file (str, optional): Output JSON file path
        
    Returns:
        Dict: Analysis results
    """
    analyzer = FacialAnalyzer()
    results = analyzer.analyze_video(video_path)
    analyzer.print_results(results)
    
    if output_file:
        analyzer.save_results(results, output_file)
        print(f"\nResults saved to: {output_file}")
    
    return results


# Command line interface
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python facial_analyzer.py <video_file> [output_file]")
        print("Example: python facial_analyzer.py interview.mp4 results.json")
        sys.exit(1)
    
    video_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        analyze_facial_video(video_path, output_path)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)