import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8080/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth endpoints
export const authAPI = {
  login: (email, password) => 
    api.post('/auth/login', { email, password }),
  
  signup: (email, password, name, role) => 
    api.post('/auth/signup', { email, password, name, role }),
  
  refresh: () => 
    api.post('/auth/refresh'),
};

// Exam endpoints
export const examAPI = {
  startExam: (examId, consentGiven) => 
    api.post('/exams/start', { examId, consentGiven }),
  
  stopExam: (sessionToken) => 
    api.post('/exams/stop', null, { params: { sessionToken } }),
};

// Proctoring endpoints
export const proctoringAPI = {
  uploadChunk: (sessionToken, chunk) => {
    const formData = new FormData();
    formData.append('sessionToken', sessionToken);
    formData.append('chunk', chunk);
    
    return api.post('/proctor/chunk', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  
  sendEvent: (sessionToken, eventType, eventData) => 
    api.post('/proctor/events', { sessionToken, eventType, eventData }),
};

// Admin endpoints
export const adminAPI = {
  getIncidents: (status = null, examId = null) => {
    const params = {};
    if (status) params.status = status;
    if (examId) params.examId = examId;
    return api.get('/admin/incidents', { params });
  },
  
  reviewIncident: (id, verdict) => 
    api.post(`/admin/incidents/${id}/review`, null, { params: { verdict } }),
  
  getClipUrl: (id) => 
    api.get(`/admin/incidents/${id}/clip`),
};

export default api;
