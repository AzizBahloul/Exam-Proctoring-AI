import { create } from 'zustand';

export const useAuthStore = create((set) => ({
  user: null,
  token: localStorage.getItem('token'),
  isAuthenticated: !!localStorage.getItem('token'),
  
  login: (userData, token) => {
    localStorage.setItem('token', token);
    set({ user: userData, token, isAuthenticated: true });
  },
  
  logout: () => {
    localStorage.removeItem('token');
    set({ user: null, token: null, isAuthenticated: false });
  },
}));

export const useExamStore = create((set) => ({
  currentSession: null,
  sessionToken: null,
  examId: null,
  
  setSession: (sessionData) => set({
    currentSession: sessionData.sessionId,
    sessionToken: sessionData.sessionToken,
  }),
  
  clearSession: () => set({
    currentSession: null,
    sessionToken: null,
    examId: null,
  }),
}));
