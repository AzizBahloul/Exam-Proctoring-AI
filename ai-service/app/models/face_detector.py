import cv2
import mediapipe as mp
import numpy as np
from typing import Dict, List

class FaceDetector:
    """
    Detects faces in frames using MediaPipe Face Detection
    """
    
    def __init__(self):
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detection = self.mp_face_detection.FaceDetection(
            model_selection=1,
            min_detection_confidence=0.5
        )
    
    def detect(self, frame: np.ndarray) -> Dict:
        """
        Detect faces in a frame
        
        Returns:
            dict with face count, bounding boxes, and confidence scores
        """
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Detect faces
        results = self.face_detection.process(rgb_frame)
        
        faces = []
        if results.detections:
            for detection in results.detections:
                bbox = detection.location_data.relative_bounding_box
                confidence = detection.score[0]
                
                h, w, _ = frame.shape
                faces.append({
                    "x": int(bbox.xmin * w),
                    "y": int(bbox.ymin * h),
                    "width": int(bbox.width * w),
                    "height": int(bbox.height * h),
                    "confidence": float(confidence)
                })
        
        avg_confidence = np.mean([f["confidence"] for f in faces]) if faces else 0.0
        
        return {
            "count": len(faces),
            "faces": faces,
            "confidence": round(float(avg_confidence), 4)
        }
    
    def __del__(self):
        if hasattr(self, 'face_detection'):
            self.face_detection.close()
