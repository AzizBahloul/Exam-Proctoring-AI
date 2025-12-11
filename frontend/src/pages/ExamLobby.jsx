import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { examAPI } from '../services/api';
import { useExamStore, useAuthStore } from '../stores/store';

export default function ExamLobby() {
  const [examId, setExamId] = useState('');
  const [consentGiven, setConsentGiven] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  
  const navigate = useNavigate();
  const setSession = useExamStore(state => state.setSession);
  const user = useAuthStore(state => state.user);
  const logout = useAuthStore(state => state.logout);

  const handleStartExam = async () => {
    if (!consentGiven) {
      setError('You must give consent to start the exam');
      return;
    }

    if (!examId) {
      setError('Please enter an exam ID');
      return;
    }

    setError('');
    setLoading(true);

    try {
      const response = await examAPI.startExam(examId, consentGiven);
      setSession(response.data);
      navigate('/exam-room');
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to start exam');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="lobby-container">
      <div className="lobby-header">
        <h1>Exam Lobby</h1>
        <div className="user-info">
          <span>Welcome, {user?.name}</span>
          <button onClick={logout} className="btn-secondary">Logout</button>
        </div>
      </div>

      <div className="lobby-content">
        <div className="exam-card">
          <h2>Start Your Exam</h2>
          
          {error && <div className="error-message">{error}</div>}
          
          <div className="form-group">
            <label>Exam ID</label>
            <input
              type="text"
              value={examId}
              onChange={(e) => setExamId(e.target.value)}
              placeholder="Enter your exam ID"
            />
          </div>

          <div className="consent-section">
            <h3>Privacy & Consent</h3>
            <p>
              By starting this exam, you consent to:
            </p>
            <ul>
              <li>Video monitoring during the exam</li>
              <li>Processing of facial detection data</li>
              <li>Storage of exam session data for 30 days</li>
              <li>Automated behavior analysis</li>
            </ul>
            
            <label className="checkbox-label">
              <input
                type="checkbox"
                checked={consentGiven}
                onChange={(e) => setConsentGiven(e.target.checked)}
              />
              I have read and agree to the above terms
            </label>
          </div>

          <div className="system-check">
            <h3>System Requirements</h3>
            <p>✓ Webcam enabled</p>
            <p>✓ Stable internet connection</p>
            <p>✓ Chrome or Firefox browser recommended</p>
          </div>

          <button 
            onClick={handleStartExam} 
            disabled={loading || !consentGiven}
            className="btn-primary"
          >
            {loading ? 'Starting exam...' : 'Start Exam'}
          </button>
        </div>
      </div>
    </div>
  );
}
