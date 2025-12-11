import cv2
import numpy as np
from typing import List
import io

def extract_frames(video_bytes: bytes, max_frames: int = 10) -> List[np.ndarray]:
    """
    Extract frames from video bytes
    
    Args:
        video_bytes: Video file content as bytes
        max_frames: Maximum number of frames to extract
        
    Returns:
        List of frames as numpy arrays
    """
    # Save bytes to temporary file
    temp_path = "/tmp/temp_video.mp4"
    with open(temp_path, "wb") as f:
        f.write(video_bytes)
    
    # Open video
    cap = cv2.VideoCapture(temp_path)
    
    frames = []
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    if total_frames == 0:
        cap.release()
        return frames
    
    # Calculate frame interval
    interval = max(1, total_frames // max_frames)
    
    frame_idx = 0
    while len(frames) < max_frames:
        ret, frame = cap.read()
        if not ret:
            break
        
        if frame_idx % interval == 0:
            frames.append(frame)
        
        frame_idx += 1
    
    cap.release()
    return frames

def create_clip(frames: List[np.ndarray], output_path: str, fps: int = 10):
    """
    Create video clip from frames
    
    Args:
        frames: List of frames
        output_path: Output video file path
        fps: Frames per second
    """
    if not frames:
        return
    
    height, width, _ = frames[0].shape
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    for frame in frames:
        out.write(frame)
    
    out.release()

def resize_frame(frame: np.ndarray, target_size: tuple = (640, 480)) -> np.ndarray:
    """Resize frame to target size"""
    return cv2.resize(frame, target_size)

def annotate_frame(frame: np.ndarray, detections: dict) -> np.ndarray:
    """
    Draw bounding boxes and labels on frame
    """
    annotated = frame.copy()
    
    # Draw face bboxes
    if "faces" in detections and detections["faces"].get("faces"):
        for face in detections["faces"]["faces"]:
            x, y, w, h = face["x"], face["y"], face["width"], face["height"]
            cv2.rectangle(annotated, (x, y), (x+w, y+h), (0, 255, 0), 2)
            cv2.putText(annotated, f"Face {face['confidence']:.2f}", 
                       (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
    
    # Draw phone bboxes
    if "phone" in detections and detections["phone"].get("objects"):
        for obj in detections["phone"]["objects"]:
            x, y, w, h = obj["x"], obj["y"], obj["width"], obj["height"]
            cv2.rectangle(annotated, (x, y), (x+w, y+h), (0, 0, 255), 2)
            cv2.putText(annotated, "Phone", 
                       (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
    
    return annotated
