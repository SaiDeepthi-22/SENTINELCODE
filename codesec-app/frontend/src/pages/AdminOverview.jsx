import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../api/client.js'

const CARDS = [
  { key: 'total_users', label: 'Total users' },
  { key: 'active_users', label: 'Active users' },
  { key: 'total_analyses', label: 'Analyses run' },
  { key: 'total_findings', label: 'Total findings' },
  { key: 'critical_findings', label: 'Critical-risk scans' },
  { key: 'high_findings', label: 'High-risk scans' },
]

export default function AdminOverview() {
  const [stats, setStats] = useState(null)

  useEffect(() => {
    api.get('/admin/stats').then(({ data }) => setStats(data))
  }, [])

  return (
    <div className="mx-auto max-w-6xl px-6 py-10">
      <h1 className="font-display text-2xl font-bold text-white">Admin overview</h1>
      <p className="mt-1 text-sm text-slate-400">Platform-wide activity across all users.</p>

      <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-3">
        {CARDS.map((c) => (
          <div key={c.key} className="rounded-2xl border border-white/10 glass p-5">
            <p className="text-xs uppercase tracking-wide text-slate-500">{c.label}</p>
            <p className="mt-2 font-display text-3xl font-bold text-white">
              {stats ? stats[c.key] : '—'}
            </p>
          </div>
        ))}
      </div>

      <div className="mt-8 grid gap-4 sm:grid-cols-3">
        <Link to="/admin/api-integration" className="rounded-xl border border-white/10 bg-white/[0.03] p-5 hover:border-accent/40 transition-colors">
          <p className="font-display font-semibold text-white">API Integration</p>
          <p className="mt-1 text-sm text-slate-400">Configure the AI provider used for enrichment and chatbot answers.</p>
        </Link>
        <Link to="/admin/history" className="rounded-xl border border-white/10 bg-white/[0.03] p-5 hover:border-accent/40 transition-colors">
          <p className="font-display font-semibold text-white">History</p>
          <p className="mt-1 text-sm text-slate-400">Browse every scan run by every user on the platform.</p>
        </Link>
        <Link to="/admin/users" className="rounded-xl border border-white/10 bg-white/[0.03] p-5 hover:border-accent/40 transition-colors">
          <p className="font-display font-semibold text-white">User management</p>
          <p className="mt-1 text-sm text-slate-400">Activate, deactivate, or remove user accounts.</p>
        </Link>
      </div>
    </div>
  )
}
