import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../api/client.js'
import RiskBadge from '../components/RiskBadge.jsx'

export default function AdminHistory() {
  const [items, setItems] = useState([])
  const [username, setUsername] = useState('')
  const [riskLevel, setRiskLevel] = useState('')
  const [loading, setLoading] = useState(true)

  const load = () => {
    setLoading(true)
    api.get('/admin/history', { params: { username: username || undefined, risk_level: riskLevel || undefined } })
      .then(({ data }) => setItems(data))
      .finally(() => setLoading(false))
  }

  useEffect(load, []) // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div className="mx-auto max-w-6xl px-6 py-10">
      <h1 className="font-display text-2xl font-bold text-white">All scan history</h1>
      <p className="mt-1 text-sm text-slate-400">Every analysis run across all users on the platform.</p>

      <form
        onSubmit={(e) => { e.preventDefault(); load() }}
        className="mt-6 flex flex-wrap items-end gap-3"
      >
        <div>
          <label className="text-xs font-medium text-slate-400">Username</label>
          <input
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            placeholder="Filter by user"
            className="mt-1 rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-sm text-white placeholder:text-slate-500 focus:outline-none focus:border-accent/60"
          />
        </div>
        <div>
          <label className="text-xs font-medium text-slate-400">Risk level</label>
          <select
            value={riskLevel}
            onChange={(e) => setRiskLevel(e.target.value)}
            className="mt-1 rounded-lg border border-white/10 bg-white/5 px-3 py-2 text-sm text-white focus:outline-none focus:border-accent/60"
          >
            <option value="">All</option>
            <option value="CRITICAL">Critical</option>
            <option value="HIGH">High</option>
            <option value="MEDIUM">Medium</option>
            <option value="LOW">Low</option>
          </select>
        </div>
        <button type="submit" className="rounded-lg bg-accent px-4 py-2 text-sm font-semibold text-white hover:bg-accent-dark">
          Apply filters
        </button>
      </form>

      {loading ? (
        <p className="mt-6 text-sm text-slate-500">Loading…</p>
      ) : items.length === 0 ? (
        <p className="mt-10 rounded-xl border border-white/10 bg-white/[0.03] px-6 py-10 text-center text-slate-400">
          No scans match these filters.
        </p>
      ) : (
        <div className="mt-6 overflow-hidden rounded-2xl border border-white/10">
          <table className="w-full text-sm">
            <thead className="bg-white/5 text-left text-xs uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-4 py-3">File</th>
                <th className="px-4 py-3">User</th>
                <th className="px-4 py-3">Language</th>
                <th className="px-4 py-3">Findings</th>
                <th className="px-4 py-3">Risk</th>
                <th className="px-4 py-3">Scanned</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              {items.map((item) => (
                <tr key={item.id} className="hover:bg-white/[0.03]">
                  <td className="px-4 py-3">
                    <Link to={`/admin/history/${item.id}`} className="font-medium text-white hover:text-accent-light">
                      {item.filename}
                    </Link>
                  </td>
                  <td className="px-4 py-3 text-slate-400">{item.username}</td>
                  <td className="px-4 py-3 text-slate-400">{item.language}</td>
                  <td className="px-4 py-3 text-slate-400">{item.total_findings}</td>
                  <td className="px-4 py-3"><RiskBadge level={item.overall_risk_level} /></td>
                  <td className="px-4 py-3 text-slate-500">{new Date(item.created_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
