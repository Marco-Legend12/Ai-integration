import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api/v1';

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add authentication token if available
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Interview API functions
export const interviewAPI = {
  start: (data) => api.post('/interview/start', data),
  get: (id) => api.get(`/interview/${id}`),
  list: (params) => api.get('/interview', { params }),
  delete: (id) => api.delete(`/interview/${id}`),
  upload: (id, formData) => api.post(`/interview/${id}/upload`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  }),
};

// Analysis API functions
export const analysisAPI = {
  process: (sessionId) => api.post(`/analysis/${sessionId}/process`),
  getStatus: (sessionId) => api.get(`/analysis/${sessionId}/status`),
  get: (id) => api.get(`/analysis/${id}`),
  getByInterview: (interviewId) => api.get(`/analysis/interview/${interviewId}`),
  list: (params) => api.get('/analysis', { params }),
  delete: (id) => api.delete(`/analysis/${id}`),
};

// Utility functions
export const formatConfidenceScore = (score) => {
  if (score >= 80) return 'Excellent';
  if (score >= 60) return 'Good';
  if (score >= 40) return 'Fair';
  return 'Needs Improvement';
};

export const formatWPM = (wpm) => {
  if (wpm >= 120 && wpm <= 160) return 'Optimal';
  if (wpm >= 100 && wpm <= 180) return 'Acceptable';
  return 'Needs Adjustment';
};

export default api;