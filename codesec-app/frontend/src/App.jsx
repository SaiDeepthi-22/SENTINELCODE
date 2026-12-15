import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import Navbar from './components/Navbar.jsx'
import Chatbot from './components/Chatbot.jsx'
import ProtectedRoute from './components/ProtectedRoute.jsx'
import { useAuth } from './context/AuthContext.jsx'

import Login from './pages/Login.jsx'
import Signup from './pages/Signup.jsx'
import Landing from './pages/Landing.jsx'
import UserDashboard from './pages/UserDashboard.jsx'
import History from './pages/History.jsx'
import HistoryDetail from './pages/HistoryDetail.jsx'
import AdminOverview from './pages/AdminOverview.jsx'
import AdminApiIntegration from './pages/AdminApiIntegration.jsx'
import AdminHistory from './pages/AdminHistory.jsx'
import AdminUsers from './pages/AdminUsers.jsx'

export default function App() {
  const { isAuthenticated, isAdmin } = useAuth()

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar />
      <main className="flex-1">
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/login" element={<Login />} />
          <Route path="/signup" element={<Signup />} />

          <Route
            path="/dashboard"
            element={<ProtectedRoute role="user"><UserDashboard /></ProtectedRoute>}
          />
          <Route
            path="/history"
            element={<ProtectedRoute role="user"><History /></ProtectedRoute>}
          />
          <Route
            path="/history/:id"
            element={<ProtectedRoute role="user"><HistoryDetail /></ProtectedRoute>}
          />

          <Route
            path="/admin"
            element={<ProtectedRoute role="admin"><AdminOverview /></ProtectedRoute>}
          />
          <Route
            path="/admin/api-integration"
            element={<ProtectedRoute role="admin"><AdminApiIntegration /></ProtectedRoute>}
          />
          <Route
            path="/admin/history"
            element={<ProtectedRoute role="admin"><AdminHistory /></ProtectedRoute>}
          />
          <Route
            path="/admin/history/:id"
            element={<ProtectedRoute role="admin"><HistoryDetail admin /></ProtectedRoute>}
          />
          <Route
            path="/admin/users"
            element={<ProtectedRoute role="admin"><AdminUsers /></ProtectedRoute>}
          />

          <Route
            path="*"
            element={<Navigate to={isAuthenticated ? (isAdmin ? '/admin' : '/dashboard') : '/'} replace />}
          />
        </Routes>
      </main>
      {isAuthenticated && !isAdmin && <Chatbot />}
      {isAuthenticated && isAdmin && <Chatbot />}
    </div>
  )
}
