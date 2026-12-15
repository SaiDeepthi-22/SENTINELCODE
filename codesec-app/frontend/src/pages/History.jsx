import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../api/client.js'
import RiskBadge from '../components/RiskBadge.jsx'

export default function History() {
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    api.get('/history')
      .then(({ data }) => setItems(data))
      .catch(() => setError('Could not load history.'))
      .finally(() => setLoading(false))
  }, [])

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this analysis record?')) return
    await api.delete(`/history/${id}`)
    setItems((prev) => prev.filter((i) => i.id !== id))
  }

  return (
    <div className="mx-auto max-w-5xl px-6 py-10">
      <h1 className="font-display text-2xl font-bold text-white">Analysis history</h1>
      <p className="mt-1 text-sm text-slate-400">Every scan you've run, most recent first.</p>

      {error && <p className="mt-4 text-sm text-red-400">{error}</p>}
      {loading ? (
        <p className="mt-6 text-sm text-slate-500">Loading…</p>
      ) : items.length === 0 ? (
        <div className="mt-10 rounded-xl border border-white/10 bg-white/[0.03] px-6 py-10 text-center text-slate-400">
          No analyses yet. Head to the <Link to="/dashboard" className="text-accent-light">Analyze</Link> page to run your first scan.
        </div>
      ) : (
        <div className="mt-6 overflow-hidden rounded-2xl border border-white/10">
          <table className="w-full text-sm">
            <thead className="bg-white/5 text-left text-xs uppercase tracking-wide text-slate-500">
              <tr>
                <th className="px-4 py-3">File</th>
                <th className="px-4 py-3">Language</th>
                <th className="px-4 py-3">Findings</th>
                <th className="px-4 py-3">Risk</th>
                <th className="px-4 py-3">Scanned</th>
                <th className="px-4 py-3"></th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              {items.map((item) => (
                <tr key={item.id} className="hover:bg-white/[0.03]">
                  <td className="px-4 py-3">
                    <Link to={`/history/${item.id}`} className="font-medium text-white hover:text-accent-light">
                      {item.filename}
                    </Link>
                    {item.ai_enriched && <span className="ml-2 text-[10px] text-emerald-400">AI</span>}
                  </td>
                  <td className="px-4 py-3 text-slate-400">{item.language}</td>
                  <td className="px-4 py-3 text-slate-400">{item.total_findings}</td>
                  <td className="px-4 py-3"><RiskBadge level={item.overall_risk_level} /></td>
                  <td className="px-4 py-3 text-slate-500">{new Date(item.created_at).toLocaleString()}</td>
                  <td className="px-4 py-3 text-right">
                    <button
                      onClick={() => handleDelete(item.id)}
                      className="text-xs text-slate-500 hover:text-red-400"
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
