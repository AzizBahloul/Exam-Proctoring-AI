export default function IncidentList({ incidents, onReview }) {
  if (!incidents || incidents.length === 0) {
    return <div className="no-incidents">No incidents to review</div>;
  }

  return (
    <div className="incident-list">
      {incidents.map((incident) => (
        <div key={incident.id} className="incident-card">
          <div className="incident-header">
            <h3>Incident #{incident.id.substring(0, 8)}</h3>
            <span className="incident-time">
              {new Date(incident.timestamp).toLocaleString()}
            </span>
          </div>

          <div className="incident-details">
            <p><strong>Exam:</strong> {incident.examId}</p>
            <p><strong>User:</strong> {incident.userId}</p>
            <p><strong>Confidence:</strong> {(incident.confidence * 100).toFixed(1)}%</p>
          </div>

          <div className="incident-summary">
            <h4>Summary</h4>
            <p>{incident.summary}</p>
          </div>

          <div className="incident-detectors">
            <h4>Detections</h4>
            <pre>{JSON.stringify(incident.detectors, null, 2)}</pre>
          </div>

          {incident.clipUrl && (
            <div className="incident-clip">
              <a href={incident.clipUrl} target="_blank" rel="noopener noreferrer">
                View Clip
              </a>
            </div>
          )}

          <div className="incident-actions">
            <button 
              onClick={() => onReview(incident.id, 'APPROVED')}
              className="btn-success"
            >
              Approve
            </button>
            <button 
              onClick={() => onReview(incident.id, 'FLAGGED')}
              className="btn-warning"
            >
              Flag
            </button>
            <button 
              onClick={() => onReview(incident.id, 'DISMISSED')}
              className="btn-secondary"
            >
              Dismiss
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}
