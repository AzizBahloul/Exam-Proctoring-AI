"""
Anonymizer for PII removal and face blurring
"""
import cv2
import numpy as np
import re
from typing import Dict, Any

def blur_faces(frame: np.ndarray, face_bboxes: list) -> np.ndarray:
    """
    Blur detected faces in frame
    
    Args:
        frame: Input frame
        face_bboxes: List of face bounding boxes
        
    Returns:
        Frame with blurred faces
    """
    blurred = frame.copy()
    
    for bbox in face_bboxes:
        x, y, w, h = bbox["x"], bbox["y"], bbox["width"], bbox["height"]
        
        # Extract face region
        face_region = blurred[y:y+h, x:x+w]
        
        # Apply Gaussian blur
        blurred_face = cv2.GaussianBlur(face_region, (99, 99), 30)
        
        # Replace original with blurred
        blurred[y:y+h, x:x+w] = blurred_face
    
    return blurred

def remove_pii_from_text(text: str) -> str:
    """
    Remove personally identifiable information from text
    """
    # Remove email addresses
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]', text)
    
    # Remove phone numbers
    text = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '[PHONE]', text)
    
    # Remove potential ID numbers
    text = re.sub(r'\b\d{6,}\b', '[ID]', text)
    
    return text

def anonymize_metadata(metadata: Dict[str, Any]) -> Dict[str, Any]:
    """
    Remove PII from metadata dictionary
    """
    anonymized = metadata.copy()
    
    # Remove or hash sensitive fields
    sensitive_fields = ["email", "name", "phone", "address", "ssn", "userId"]
    
    for field in sensitive_fields:
        if field in anonymized:
            if isinstance(anonymized[field], str):
                anonymized[field] = hash_string(anonymized[field])
    
    return anonymized

def hash_string(value: str) -> str:
    """Create a simple hash of string (for demonstration)"""
    import hashlib
    return hashlib.sha256(value.encode()).hexdigest()[:16]
