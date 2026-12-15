import React, { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import api from '../api/client.js'
import RiskBadge from '../components/RiskBadge.jsx'
import FindingCard from '../components/FindingCard.jsx'

export default function HistoryDetail({ admin = false }) {
  const { id } = useParams()
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    const url = admin ? `/admin/history/${id}` : `/history/${id}`
    api.get(url)
      .then((res) => setData(res.data))
      .catch(() => setError('Could not load this record.'))
  }, [id, admin])

  if (error) return <p className="mx-auto max-w-3xl px-6 py-10 text-red-400">{error}</p>
  if (!data) return <p className="mx-auto max-w-3xl px-6 py-10 text-slate-500">Loading…</p>

  return (
    <div className="mx-auto max-w-4xl px-6 py-10">
      <Link to={admin ? '/admin/history' : '/history'} className="text-xs text-accent-light hover:text-white">
        ← Back to history
      </Link>

      <div className="mt-4 flex items-start justify-between flex-wrap gap-3">
        <div>
          <h1 className="font-display text-2xl font-bold text-white">{data.filename}</h1>
          <p className="mt-1 text-sm text-slate-400">
            {data.language} &middot; {new Date(data.created_at).toLocaleString()}
            {data.username && <> &middot; by {data.username}</>}
          </p>
        </div>
        <RiskBadge level={data.overall_risk_level} />
      </div>

      <div className="mt-6 grid grid-cols-3 gap-3">
        <div className="rounded-xl border border-white/10 bg-white/[0.03] px-4 py-3">
          <p className="text-xs text-slate-500">Overall risk score</p>
          <p className="text-xl font-bold text-white">{data.overall_risk_score.toFixed(2)}</p>
        </div>
        <div className="rounded-xl border border-white/10 bg-white/[0.03] px-4 py-3">
          <p className="text-xs text-slate-500">Total findings</p>
          <p className="text-xl font-bold text-white">{data.total_findings}</p>
        </div>
        <div className="rounded-xl border border-white/10 bg-white/[0.03] px-4 py-3">
          <p className="text-xs text-slate-500">AI enriched</p>
          <p className="text-xl font-bold text-white">{data.ai_enriched ? 'Yes' : 'No'}</p>
        </div>
      </div>

      <div className="mt-8 space-y-3">
        {data.findings.map((f, i) => <FindingCard key={i} finding={f} />)}
      </div>

      {data.code_snippet && (
        <div className="mt-8">
          <h3 className="font-display text-sm font-bold text-white">Original source</h3>
          <pre className="code-scroll mt-2 max-h-96 overflow-auto rounded-xl border border-white/10 bg-black/30 px-4 py-3 text-xs text-slate-300">
            {data.code_snippet}
          </pre>
        </div>
      )}
    </div>
  )
}
