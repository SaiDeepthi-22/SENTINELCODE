import React from 'react'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'

function ShieldMark() {
  return (
    <svg width="26" height="26" viewBox="0 0 24 24" fill="none">
      <path
        d="M12 2 L20 5.5 V11.5 C20 16.5 16.5 20 12 22 C7.5 20 4 16.5 4 11.5 V5.5 Z"
        stroke="#818cf8" strokeWidth="1.6" fill="rgba(99,102,241,0.12)"
      />
      <path d="M8.5 12 L11 14.5 L15.5 9" stroke="#818cf8" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

const linkClass = ({ isActive }) =>
  `px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
    isActive ? 'text-white bg-white/10' : 'text-slate-400 hover:text-white hover:bg-white/5'
  }`

export default function Navbar() {
  const { isAuthenticated, isAdmin, username, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <header className="sticky top-0 z-40 border-b border-white/5 glass">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-3">
        <Link to="/" className="flex items-center gap-2.5">
          <ShieldMark />
          <span className="font-display text-lg font-bold tracking-tight text-white">
            Sentinel<span className="text-accent-light">Code</span>
          </span>
        </Link>

        {isAuthenticated && (
          <nav className="flex items-center gap-1">
            {isAdmin ? (
              <>
                <NavLink to="/admin" className={linkClass} end>Overview</NavLink>
                <NavLink to="/admin/api-integration" className={linkClass}>API Integration</NavLink>
                <NavLink to="/admin/history" className={linkClass}>History</NavLink>
                <NavLink to="/admin/users" className={linkClass}>User Management</NavLink>
              </>
            ) : (
              <>
                <NavLink to="/dashboard" className={linkClass} end>Analyze</NavLink>
                <NavLink to="/history" className={linkClass}>History</NavLink>
              </>
            )}
          </nav>
        )}

        <div className="flex items-center gap-3">
          {isAuthenticated ? (
            <>
              <div className="hidden sm:flex flex-col items-end leading-tight">
                <span className="text-sm font-semibold text-white">{username}</span>
                <span className="text-[11px] uppercase tracking-wide text-slate-500">
                  {isAdmin ? 'Administrator' : 'User'}
                </span>
              </div>
              <button
                onClick={handleLogout}
                className="rounded-lg border border-white/10 px-3 py-1.5 text-sm font-medium text-slate-300 hover:border-red-400/40 hover:text-red-400 transition-colors"
              >
                Sign out
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="text-sm font-medium text-slate-300 hover:text-white">
                Sign in
              </Link>
              <Link
                to="/signup"
                className="rounded-lg bg-accent px-4 py-2 text-sm font-semibold text-white hover:bg-accent-dark transition-colors"
              >
                Get started
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  )
}
