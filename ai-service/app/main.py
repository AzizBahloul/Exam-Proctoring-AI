from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.models.face_detector import FaceDetector
from app.models.phone_detector import PhoneDetector
from app.models.behavior_analyzer import BehaviorAnalyzer
from app.utils.video_utils import extract_frames, create_clip
import numpy as np
import cv2
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Exam Proctor AI Service")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize models
face_detector = FaceDetector()
phone_detector = PhoneDetector()
behavior_analyzer = BehaviorAnalyzer()

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "ai-proctoring"}

@app.post("/infer/frame")
async def infer_frame(file: UploadFile = File(...)):
    """
    Analyze a single frame for proctoring violations
    """
    try:
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            raise HTTPException(status_code=400, detail="Invalid image")
        
        # Run detectors
        face_results = face_detector.detect(frame)
        phone_results = phone_detector.detect(frame)
        behavior_results = behavior_analyzer.analyze_frame(frame)
        
        # Calculate confidence
        confidence = calculate_confidence(face_results, phone_results, behavior_results)
        
        # Generate summary
        summary = generate_summary(face_results, phone_results, behavior_results)
        
        response = {
            "detectors": {
                "faces": face_results,
                "phone": phone_results,
                "behavior": behavior_results
            },
            "confidence": confidence,
            "summary": summary,
            "violations": []
        }
        
        # Check for violations
        if face_results.get("count", 0) > 1:
            response["violations"].append("MULTIPLE_FACES")
        if face_results.get("count", 0) == 0:
            response["violations"].append("NO_FACE")
        if phone_results.get("detected", False):
            response["violations"].append("PHONE_DETECTED")
        if behavior_results.get("attention_score", 1.0) < 0.3:
            response["violations"].append("LOW_ATTENTION")
        
        return response
        
    except Exception as e:
        logger.error(f"Error processing frame: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/infer/chunk")
async def infer_chunk(file: UploadFile = File(...)):
    """
    Analyze a video chunk for proctoring violations
    """
    try:
        contents = await file.read()
        
        # Extract frames from video chunk
        frames = extract_frames(contents, max_frames=10)
        
        if not frames:
            raise HTTPException(status_code=400, detail="No frames extracted")
        
        # Analyze each frame
        all_results = []
        for frame in frames:
            face_results = face_detector.detect(frame)
            phone_results = phone_detector.detect(frame)
            behavior_results = behavior_analyzer.analyze_frame(frame)
            
            all_results.append({
                "faces": face_results,
                "phone": phone_results,
                "behavior": behavior_results
            })
        
        # Aggregate results
        aggregated = aggregate_results(all_results)
        confidence = calculate_confidence_from_aggregate(aggregated)
        summary = generate_summary_from_aggregate(aggregated)
        
        return {
            "detectors": aggregated,
            "confidence": confidence,
            "summary": summary,
            "frame_count": len(frames)
        }
        
    except Exception as e:
        logger.error(f"Error processing chunk: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def calculate_confidence(face_results, phone_results, behavior_results):
    """Calculate overall confidence score"""
    score = 0.0
    count = 0
    
    if "confidence" in face_results:
        score += face_results["confidence"]
        count += 1
    if "confidence" in phone_results:
        score += phone_results["confidence"]
        count += 1
    if "attention_score" in behavior_results:
        score += behavior_results["attention_score"]
        count += 1
    
    return round(score / count if count > 0 else 0.0, 4)

def generate_summary(face_results, phone_results, behavior_results):
    """Generate human-readable summary"""
    parts = []
    
    face_count = face_results.get("count", 0)
    if face_count == 0:
        parts.append("No face detected in frame")
    elif face_count > 1:
        parts.append(f"{face_count} faces detected in frame")
    else:
        parts.append("Single face detected")
    
    if phone_results.get("detected", False):
        parts.append("phone or mobile device detected")
    
    attention = behavior_results.get("attention_score", 1.0)
    if attention < 0.5:
        parts.append("low attention detected")
    
    return ". ".join(parts) + "."

def aggregate_results(all_results):
    """Aggregate results from multiple frames"""
    total = len(all_results)
    
    faces_detected = sum(1 for r in all_results if r["faces"].get("count", 0) > 0)
    multiple_faces = sum(1 for r in all_results if r["faces"].get("count", 0) > 1)
    phones_detected = sum(1 for r in all_results if r["phone"].get("detected", False))
    
    avg_attention = np.mean([r["behavior"].get("attention_score", 0.5) for r in all_results])
    
    return {
        "faces_detected_ratio": faces_detected / total,
        "multiple_faces_ratio": multiple_faces / total,
        "phone_detected_ratio": phones_detected / total,
        "average_attention": round(float(avg_attention), 4)
    }

def calculate_confidence_from_aggregate(aggregated):
    """Calculate confidence from aggregated results"""
    # Higher is worse for violations
    violation_score = (
        aggregated["multiple_faces_ratio"] * 0.4 +
        aggregated["phone_detected_ratio"] * 0.4 +
        (1 - aggregated["average_attention"]) * 0.2
    )
    return round(violation_score, 4)

def generate_summary_from_aggregate(aggregated):
    """Generate summary from aggregated results"""
    parts = []
    
    if aggregated["multiple_faces_ratio"] > 0.3:
        parts.append(f"Multiple faces detected in {int(aggregated['multiple_faces_ratio']*100)}% of frames")
    
    if aggregated["phone_detected_ratio"] > 0.2:
        parts.append(f"Phone detected in {int(aggregated['phone_detected_ratio']*100)}% of frames")
    
    if aggregated["average_attention"] < 0.5:
        parts.append(f"Low attention score: {aggregated['average_attention']:.2f}")
    
    if not parts:
        return "No violations detected in video chunk"
    
    return ". ".join(parts) + "."

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
