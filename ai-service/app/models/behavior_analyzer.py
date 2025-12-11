import cv2
import mediapipe as mp
import numpy as np
from typing import Dict, List

class BehaviorAnalyzer:
    """
    Analyzes user behavior including:
    - Head pose (looking away)
    - Eye gaze
    - Attention metrics
    """
    
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Frame history for temporal analysis
        self.frame_history = []
        self.max_history = 30  # ~1 second at 30fps
    
    def analyze_frame(self, frame: np.ndarray) -> Dict:
        """
        Analyze behavior in a single frame
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        if not results.multi_face_landmarks:
            return {
                "attention_score": 0.0,
                "head_pose": "unknown",
                "looking_away": True,
                "confidence": 0.0
            }
        
        landmarks = results.multi_face_landmarks[0]
        
        # Calculate head pose
        head_pose = self._estimate_head_pose(landmarks, frame.shape)
        
        # Calculate attention score
        attention_score = self._calculate_attention(head_pose)
        
        # Determine if looking away
        looking_away = abs(head_pose["yaw"]) > 30 or abs(head_pose["pitch"]) > 25
        
        # Store in history
        self.frame_history.append({
            "attention": attention_score,
            "looking_away": looking_away
        })
        if len(self.frame_history) > self.max_history:
            self.frame_history.pop(0)
        
        return {
            "attention_score": round(attention_score, 4),
            "head_pose": head_pose,
            "looking_away": looking_away,
            "confidence": 0.8
        }
    
    def _estimate_head_pose(self, landmarks, frame_shape) -> Dict:
        """
        Estimate head pose (yaw, pitch, roll) from face landmarks
        """
        h, w, _ = frame_shape
        
        # Get key landmark points
        # Nose tip
        nose = landmarks.landmark[1]
        # Left eye
        left_eye = landmarks.landmark[33]
        # Right eye
        right_eye = landmarks.landmark[263]
        # Mouth center
        mouth = landmarks.landmark[13]
        
        # Simple pose estimation based on landmark positions
        # Convert to pixel coordinates
        nose_x, nose_y = int(nose.x * w), int(nose.y * h)
        left_eye_x = int(left_eye.x * w)
        right_eye_x = int(right_eye.x * w)
        
        # Calculate yaw (left-right rotation)
        face_center_x = w / 2
        yaw = (nose_x - face_center_x) / (w / 2) * 45  # Rough estimate in degrees
        
        # Calculate pitch (up-down rotation)
        face_center_y = h / 2
        pitch = (nose_y - face_center_y) / (h / 2) * 30
        
        return {
            "yaw": float(yaw),
            "pitch": float(pitch),
            "roll": 0.0  # Simplified
        }
    
    def _calculate_attention(self, head_pose: Dict) -> float:
        """
        Calculate attention score (0-1) based on head pose
        Higher score = more attentive
        """
        yaw = abs(head_pose["yaw"])
        pitch = abs(head_pose["pitch"])
        
        # Penalize extreme angles
        yaw_score = max(0, 1 - (yaw / 45))
        pitch_score = max(0, 1 - (pitch / 30))
        
        attention = (yaw_score + pitch_score) / 2
        return max(0.0, min(1.0, attention))
    
    def __del__(self):
        if hasattr(self, 'face_mesh'):
            self.face_mesh.close()
