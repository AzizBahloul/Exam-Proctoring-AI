import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { useAuthStore } from './stores/store';
import Login from './pages/Login';
import Signup from './pages/Signup';
import ExamLobby from './pages/ExamLobby';
import ExamRoom from './pages/ExamRoom';
import AdminDashboard from './pages/AdminDashboard';

function PrivateRoute({ children }) {
  const isAuthenticated = useAuthStore(state => state.isAuthenticated);
  return isAuthenticated ? children : <Navigate to="/login" />;
}

function App() {
  return (
    <Router>
      <div className="app">
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/signup" element={<Signup />} />
          
          <Route path="/exam-lobby" element={
            <PrivateRoute>
              <ExamLobby />
            </PrivateRoute>
          } />
          
          <Route path="/exam-room" element={
            <PrivateRoute>
              <ExamRoom />
            </PrivateRoute>
          } />
          
          <Route path="/admin" element={
            <PrivateRoute>
              <AdminDashboard />
            </PrivateRoute>
          } />
          
          <Route path="/" element={<Navigate to="/login" />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
