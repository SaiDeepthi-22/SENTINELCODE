import React, { createContext, useContext, useState, useCallback } from 'react'
import api from '../api/client.js'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [token, setToken] = useState(localStorage.getItem('sentinel_token'))
  const [role, setRole] = useState(localStorage.getItem('sentinel_role'))
  const [username, setUsername] = useState(localStorage.getItem('sentinel_username'))

  const login = useCallback(async (usernameInput, password) => {
    const { data } = await api.post('/auth/login', { username: usernameInput, password })
    localStorage.setItem('sentinel_token', data.access_token)
    localStorage.setItem('sentinel_role', data.role)
    localStorage.setItem('sentinel_username', data.username)
    setToken(data.access_token)
    setRole(data.role)
    setUsername(data.username)
    return data
  }, [])

  const signup = useCallback(async (payload) => {
    await api.post('/auth/signup', payload)
  }, [])

  const logout = useCallback(() => {
    localStorage.removeItem('sentinel_token')
    localStorage.removeItem('sentinel_role')
    localStorage.removeItem('sentinel_username')
    setToken(null)
    setRole(null)
    setUsername(null)
  }, [])

  const value = {
    token,
    role,
    username,
    isAuthenticated: !!token,
    isAdmin: role === 'admin',
    login,
    signup,
    logout,
  }

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}
