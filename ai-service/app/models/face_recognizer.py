"""
Face recognition for identity verification
Stores and compares face embeddings (anonymized)
"""
import cv2
import numpy as np
from typing import Optional, List

class FaceRecognizer:
    """
    Creates face embeddings for identity verification
    Uses simple feature-based approach (can be replaced with deep learning)
    """
    
    def __init__(self):
        # In production, load a pretrained face recognition model
        # e.g., FaceNet, ArcFace, or similar
        pass
    
    def create_embedding(self, frame: np.ndarray, face_bbox: dict) -> np.ndarray:
        """
        Create face embedding from a face region
        
        Args:
            frame: Full frame image
            face_bbox: Bounding box dict with x, y, width, height
            
        Returns:
            Embedding vector (128-dim or similar)
        """
        # Extract face region
        x, y, w, h = face_bbox["x"], face_bbox["y"], face_bbox["width"], face_bbox["height"]
        face_region = frame[y:y+h, x:x+w]
        
        if face_region.size == 0:
            return np.zeros(128)
        
        # Resize to standard size
        face_resized = cv2.resize(face_region, (160, 160))
        
        # Convert to grayscale
        face_gray = cv2.cvtColor(face_resized, cv2.COLOR_BGR2GRAY)
        
        # Simple feature extraction (placeholder)
        # In production, use a deep learning model
        features = cv2.resize(face_gray, (8, 16)).flatten()
        
        # Normalize
        embedding = features / (np.linalg.norm(features) + 1e-6)
        
        return embedding
    
    def compare_embeddings(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Compare two face embeddings
        
        Returns:
            Similarity score (0-1, higher = more similar)
        """
        # Cosine similarity
        similarity = np.dot(embedding1, embedding2) / (
            np.linalg.norm(embedding1) * np.linalg.norm(embedding2) + 1e-6
        )
        return float(similarity)
    
    def verify_identity(self, current_embedding: np.ndarray, 
                       stored_embeddings: List[np.ndarray],
                       threshold: float = 0.6) -> bool:
        """
        Verify if current embedding matches any stored embeddings
        """
        if not stored_embeddings:
            return False
        
        max_similarity = max(
            self.compare_embeddings(current_embedding, stored)
            for stored in stored_embeddings
        )
        
        return max_similarity >= threshold
