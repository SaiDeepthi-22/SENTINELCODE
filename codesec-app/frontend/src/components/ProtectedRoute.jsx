import React from 'react'
import { Navigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'

export default function ProtectedRoute({ children, role }) {
  const { isAuthenticated, role: currentRole } = useAuth()

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }
  if (role && currentRole !== role) {
    return <Navigate to={currentRole === 'admin' ? '/admin' : '/dashboard'} replace />
  }
  return children
}
