import { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useWebcam } from '../hooks/useWebcam';
import { useExamStore } from '../stores/store';
import { examAPI, proctoringAPI } from '../services/api';
import WebcamCapture from '../components/WebcamCapture';
import VideoChunkUploader from '../components/VideoChunkUploader';

export default function ExamRoom() {
  const [isActive, setIsActive] = useState(true);
  const [status, setStatus] = useState('connected');
  const [uploading, setUploading] = useState(false);
  
  const navigate = useNavigate();
  const { stream, startWebcam, stopWebcam } = useWebcam();
  const sessionToken = useExamStore(state => state.sessionToken);
  const clearSession = useExamStore(state => state.clearSession);

  useEffect(() => {
    if (!sessionToken) {
      navigate('/exam-lobby');
      return;
    }

    // Start webcam
    startWebcam();

    // Detect tab changes
    const handleVisibilityChange = () => {
      if (document.hidden) {
        proctoringAPI.sendEvent(sessionToken, 'TAB_SWITCH', {
          timestamp: Date.now()
        });
      }
    };

    const handleBlur = () => {
      proctoringAPI.sendEvent(sessionToken, 'WINDOW_BLUR', {
        timestamp: Date.now()
      });
    };

    document.addEventListener('visibilitychange', handleVisibilityChange);
    window.addEventListener('blur', handleBlur);

    return () => {
      document.removeEventListener('visibilitychange', handleVisibilityChange);
      window.removeEventListener('blur', handleBlur);
      stopWebcam();
    };
  }, [sessionToken]);

  const handleEndExam = async () => {
    try {
      await examAPI.stopExam(sessionToken);
      clearSession();
      stopWebcam();
      navigate('/exam-lobby');
    } catch (err) {
      console.error('Failed to end exam:', err);
    }
  };

  const handleChunkReady = async (chunk) => {
    setUploading(true);
    try {
      await proctoringAPI.uploadChunk(sessionToken, chunk);
      setStatus('chunk uploaded');
    } catch (err) {
      setStatus('upload failed');
      console.error('Chunk upload failed:', err);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="exam-room">
      <div className="exam-header">
        <h2>Exam in Progress</h2>
        <div className="status-indicators">
          <span className={`status ${status}`}>Status: {status}</span>
          {uploading && <span className="uploading">Uploading...</span>}
        </div>
      </div>

      <div className="exam-content">
        <div className="exam-main">
          <h3>Exam Questions</h3>
          <p>Your exam content would appear here...</p>
          <p>This is a demo interface. In production, this would be integrated with your LMS or exam platform.</p>
        </div>

        <div className="exam-sidebar">
          <WebcamCapture stream={stream} />
          {stream && (
            <VideoChunkUploader 
              stream={stream} 
              onChunkReady={handleChunkReady}
              sessionToken={sessionToken}
            />
          )}
          
          <div className="exam-controls">
            <button onClick={handleEndExam} className="btn-danger">
              End Exam
            </button>
          </div>

          <div className="proctoring-notice">
            <p>⚠️ You are being monitored</p>
            <ul>
              <li>Keep your face visible</li>
              <li>Stay in frame</li>
              <li>No phones or devices</li>
              <li>Don't switch tabs</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
