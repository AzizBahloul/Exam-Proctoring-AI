import { useState, useEffect } from 'react';
import { adminAPI } from '../services/api';
import { useAuthStore } from '../stores/store';
import IncidentList from '../components/IncidentList';

export default function AdminDashboard() {
  const [incidents, setIncidents] = useState([]);
  const [filter, setFilter] = useState('PENDING');
  const [loading, setLoading] = useState(false);
  
  const user = useAuthStore(state => state.user);
  const logout = useAuthStore(state => state.logout);

  useEffect(() => {
    loadIncidents();
  }, [filter]);

  const loadIncidents = async () => {
    setLoading(true);
    try {
      const response = await adminAPI.getIncidents(filter);
      setIncidents(response.data);
    } catch (err) {
      console.error('Failed to load incidents:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleReview = async (incidentId, verdict) => {
    try {
      await adminAPI.reviewIncident(incidentId, verdict);
      loadIncidents(); // Reload
    } catch (err) {
      console.error('Review failed:', err);
    }
  };

  return (
    <div className="admin-dashboard">
      <div className="admin-header">
        <h1>Admin Dashboard</h1>
        <div className="user-info">
          <span>Welcome, {user?.name}</span>
          <button onClick={logout} className="btn-secondary">Logout</button>
        </div>
      </div>

      <div className="admin-controls">
        <h2>Incidents Review</h2>
        <div className="filter-buttons">
          <button 
            className={filter === 'PENDING' ? 'active' : ''}
            onClick={() => setFilter('PENDING')}
          >
            Pending
          </button>
          <button 
            className={filter === 'FLAGGED' ? 'active' : ''}
            onClick={() => setFilter('FLAGGED')}
          >
            Flagged
          </button>
          <button 
            className={filter === 'APPROVED' ? 'active' : ''}
            onClick={() => setFilter('APPROVED')}
          >
            Approved
          </button>
          <button 
            className={filter === 'DISMISSED' ? 'active' : ''}
            onClick={() => setFilter('DISMISSED')}
          >
            Dismissed
          </button>
        </div>
      </div>

      {loading ? (
        <div className="loading">Loading incidents...</div>
      ) : (
        <IncidentList incidents={incidents} onReview={handleReview} />
      )}
    </div>
  );
}
