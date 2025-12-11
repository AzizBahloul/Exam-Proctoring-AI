"""
Worker to consume video chunks from queue and process them
"""
import pika
import json
import logging
from app.models.face_detector import FaceDetector
from app.models.phone_detector import PhoneDetector
from app.models.behavior_analyzer import BehaviorAnalyzer
import numpy as np
import cv2
import requests

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class VideoProcessor:
    """
    Processes video chunks from RabbitMQ queue
    """
    
    def __init__(self, rabbitmq_host: str = "localhost", backend_url: str = "http://localhost:8080"):
        self.rabbitmq_host = rabbitmq_host
        self.backend_url = backend_url
        
        # Initialize models
        self.face_detector = FaceDetector()
        self.phone_detector = PhoneDetector()
        self.behavior_analyzer = BehaviorAnalyzer()
        
        logger.info("VideoProcessor initialized")
    
    def process_chunk(self, chunk_data: dict):
        """
        Process a video chunk
        """
        try:
            session_id = chunk_data["sessionId"]
            exam_id = chunk_data["examId"]
            user_id = chunk_data["userId"]
            chunk_bytes = bytes(chunk_data["chunkData"])
            
            logger.info(f"Processing chunk for session {session_id}")
            
            # Decode chunk to frame
            nparr = np.frombuffer(chunk_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if frame is None:
                logger.warning("Failed to decode frame")
                return
            
            # Run detectors
            face_results = self.face_detector.detect(frame)
            phone_results = self.phone_detector.detect(frame)
            behavior_results = self.behavior_analyzer.analyze_frame(frame)
            
            # Check for violations
            violations = []
            if face_results.get("count", 0) > 1:
                violations.append("MULTIPLE_FACES")
            if face_results.get("count", 0) == 0:
                violations.append("NO_FACE")
            if phone_results.get("detected", False):
                violations.append("PHONE_DETECTED")
            if behavior_results.get("attention_score", 1.0) < 0.3:
                violations.append("LOW_ATTENTION")
            
            # If violations found, create incident
            if violations:
                confidence = self._calculate_confidence(face_results, phone_results, behavior_results)
                summary = self._generate_summary(violations, face_results, phone_results, behavior_results)
                
                incident_data = {
                    "sessionId": session_id,
                    "examId": exam_id,
                    "userId": user_id,
                    "detectors": {
                        "faces": face_results,
                        "phone": phone_results,
                        "behavior": behavior_results
                    },
                    "confidence": confidence,
                    "summary": summary,
                    "violations": violations
                }
                
                # Send to backend webhook
                self._report_incident(incident_data)
                
                logger.info(f"Incident reported for session {session_id}: {violations}")
            
        except Exception as e:
            logger.error(f"Error processing chunk: {e}", exc_info=True)
    
    def _calculate_confidence(self, face_results, phone_results, behavior_results):
        """Calculate confidence score"""
        scores = []
        if "confidence" in face_results:
            scores.append(face_results["confidence"])
        if "confidence" in phone_results:
            scores.append(phone_results["confidence"])
        if "attention_score" in behavior_results:
            scores.append(1 - behavior_results["attention_score"])  # Invert for violation
        
        return round(sum(scores) / len(scores) if scores else 0.0, 4)
    
    def _generate_summary(self, violations, face_results, phone_results, behavior_results):
        """Generate incident summary"""
        parts = []
        
        if "MULTIPLE_FACES" in violations:
            count = face_results.get("count", 0)
            parts.append(f"Multiple faces detected ({count} faces)")
        
        if "NO_FACE" in violations:
            parts.append("No face detected in frame")
        
        if "PHONE_DETECTED" in violations:
            parts.append("Mobile phone or device detected")
        
        if "LOW_ATTENTION" in violations:
            score = behavior_results.get("attention_score", 0)
            parts.append(f"Low attention detected (score: {score:.2f})")
        
        return ". ".join(parts) + "."
    
    def _report_incident(self, incident_data):
        """Send incident to backend"""
        try:
            response = requests.post(
                f"{self.backend_url}/api/webhook/incident",
                json=incident_data,
                timeout=5
            )
            response.raise_for_status()
        except Exception as e:
            logger.error(f"Failed to report incident: {e}")
    
    def start(self):
        """Start consuming from queue"""
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(host=self.rabbitmq_host)
        )
        channel = connection.channel()
        
        # Declare queue
        channel.queue_declare(queue='video.chunks', durable=True)
        
        def callback(ch, method, properties, body):
            try:
                chunk_data = json.loads(body)
                self.process_chunk(chunk_data)
                ch.basic_ack(delivery_tag=method.delivery_tag)
            except Exception as e:
                logger.error(f"Error in callback: {e}")
                ch.basic_nack(delivery_tag=method.delivery_tag)
        
        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(queue='video.chunks', on_message_callback=callback)
        
        logger.info("Worker started, waiting for messages...")
        channel.start_consuming()

if __name__ == "__main__":
    processor = VideoProcessor()
    processor.start()
