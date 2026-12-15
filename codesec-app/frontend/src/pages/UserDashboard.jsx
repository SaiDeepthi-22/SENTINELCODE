import React, { useState, useRef } from 'react'
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts'
import api from '../api/client.js'
import RiskBadge from '../components/RiskBadge.jsx'
import FindingCard from '../components/FindingCard.jsx'

const SEVERITY_COLORS = { CRITICAL: '#ef4444', HIGH: '#f97316', MEDIUM: '#f59e0b', LOW: '#22c55e' }

const SAMPLE_CODE = `import subprocess
import hashlib

DATABASE_PASSWORD = "admin123"
API_KEY = "sk_test_123456789"

def get_user(user_id):
    query = "SELECT * FROM users WHERE id=" + user_id
    cursor.execute(query)
    return cursor.fetchone()

def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()

def run_backup(path):
    subprocess.check_output("tar -czf backup.tar.gz " + path, shell=True)
`

export default function UserDashboard() {
  const [code, setCode] = useState('')
  const [filename, setFilename] = useState('snippet.py')
  const [useAi, setUseAi] = useState(true)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)
  const fileInputRef = useRef(null)

  const handleFileChange = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    setError('')
    setLoading(true)
    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('use_ai', String(useAi))
      const { data } = await api.post('/analyze/file', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setResult(data)
      setFilename(file.name)
    } catch (err) {
      setError(err.response?.data?.detail || 'Analysis failed.')
    } finally {
      setLoading(false)
      if (fileInputRef.current) fileInputRef.current.value = ''
    }
  }

  const handleAnalyze = async () => {
    if (!code.trim()) {
      setError('Paste some code first, or upload a file.')
      return
    }
    setError('')
    setLoading(true)
    try {
      const { data } = await api.post('/analyze', { filename, code, use_ai: useAi })
      setResult(data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Analysis failed.')
    } finally {
      setLoading(false)
    }
  }

  const loadSample = () => {
    setCode(SAMPLE_CODE)
    setFilename('sample_vulnerable.py')
  }

  const pieData = result
    ? Object.entries(result.severity_breakdown).filter(([, v]) => v > 0).map(([k, v]) => ({ name: k, value: v }))
    : []

  return (
    <div className="mx-auto max-w-6xl px-6 py-10">
      <div className="flex items-end justify-between flex-wrap gap-3">
        <div>
          <h1 className="font-display text-2xl font-bold text-white">Analyze code</h1>
          <p className="mt-1 text-sm text-slate-400">
            Paste a snippet or upload a file in any programming language. Findings are scored and saved to your history.
          </p>
        </div>
        <button
          onClick={loadSample}
          className="rounded-lg border border-white/10 px-3 py-2 text-xs font-medium text-slate-300 hover:border-white/25"
        >
          Load vulnerable sample
        </button>
      </div>

      <div className="mt-6 grid gap-6 lg:grid-cols-5">
        <div className="lg:col-span-3 rounded-2xl border border-white/10 glass p-5">
          <div className="flex items-center justify-between gap-3 flex-wrap">
            <input
              value={filename}
              onChange={(e) => setFilename(e.target.value)}
              className="w-56 rounded-lg border border-white/10 bg-white/5 px-3 py-1.5 text-sm font-mono text-white focus:outline-none focus:border-accent/60"
              placeholder="filename.ext"
            />
            <div className="flex items-center gap-3">
              <label className="flex items-center gap-2 text-xs text-slate-400">
                <input type="checkbox" checked={useAi} onChange={(e) => setUseAi(e.target.checked)} className="accent-accent" />
                AI-enrich top findings
              </label>
              <button
                onClick={() => fileInputRef.current?.click()}
                className="rounded-lg border border-white/10 px-3 py-1.5 text-xs font-medium text-slate-300 hover:border-white/25"
              >
                Upload file
              </button>
              <input ref={fileInputRef} type="file" onChange={handleFileChange} className="hidden" />
            </div>
          </div>

          <textarea
            value={code}
            onChange={(e) => setCode(e.target.value)}
            placeholder="Paste your source code here…"
            spellCheck={false}
            className="code-scroll mt-4 h-80 w-full resize-none rounded-xl border border-white/10 bg-black/30 px-4 py-3 text-sm text-slate-200 placeholder:text-slate-500 focus:outline-none focus:border-accent/60"
          />

          {error && (
            <p className="mt-3 rounded-lg border border-red-500/30 bg-red-500/10 px-3 py-2 text-sm text-red-300">{error}</p>
          )}

          <button
            onClick={handleAnalyze}
            disabled={loading}
            className="mt-4 w-full rounded-lg bg-accent px-4 py-2.5 text-sm font-semibold text-white hover:bg-accent-dark disabled:opacity-50"
          >
            {loading ? 'Scanning…' : 'Run security analysis'}
          </button>
        </div>

        <div className="lg:col-span-2 rounded-2xl border border-white/10 glass p-5">
          <h3 className="font-display text-sm font-bold text-white">Result summary</h3>
          {!result ? (
            <div className="mt-10 flex flex-col items-center text-center text-slate-500">
              <p className="text-sm">Run an analysis to see a risk breakdown here.</p>
            </div>
          ) : (
            <>
              <div className="mt-4 flex items-center justify-between rounded-xl border border-white/10 bg-white/[0.03] px-4 py-3">
                <div>
                  <p className="text-xs text-slate-400">Overall risk</p>
                  <p className="font-display text-2xl font-bold text-white">{result.overall_risk_score.toFixed(2)}</p>
                </div>
                <RiskBadge level={result.overall_risk_level} />
              </div>

              <div className="mt-4 grid grid-cols-2 gap-3 text-xs text-slate-400">
                <div className="rounded-lg border border-white/10 px-3 py-2">
                  <p className="text-slate-500">Findings</p>
                  <p className="text-lg font-semibold text-white">{result.total_findings}</p>
                </div>
                <div className="rounded-lg border border-white/10 px-3 py-2">
                  <p className="text-slate-500">Language</p>
                  <p className="text-lg font-semibold text-white">{result.language}</p>
                </div>
              </div>

              {pieData.length > 0 && (
                <div className="mt-4 h-48">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie data={pieData} dataKey="value" nameKey="name" innerRadius={45} outerRadius={70} paddingAngle={3}>
                        {pieData.map((entry) => (
                          <Cell key={entry.name} fill={SEVERITY_COLORS[entry.name]} />
                        ))}
                      </Pie>
                      <Tooltip contentStyle={{ background: '#111827', border: '1px solid rgba(255,255,255,0.1)' }} />
                      <Legend wrapperStyle={{ fontSize: 11 }} />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              )}

              {result.ai_enriched && (
                <p className="mt-3 text-xs text-emerald-400">✓ Top findings enriched with AI analysis</p>
              )}
            </>
          )}
        </div>
      </div>

      {result && (
        <div className="mt-8">
          <h3 className="font-display text-lg font-bold text-white">
            Findings ({result.total_findings})
          </h3>
          {result.findings.length === 0 ? (
            <p className="mt-3 rounded-xl border border-emerald-500/20 bg-emerald-500/5 px-4 py-6 text-center text-emerald-300">
              No known vulnerability patterns detected in this code. 🎉
            </p>
          ) : (
            <div className="mt-4 space-y-3">
              {result.findings
                .slice()
                .sort((a, b) => b.risk_score - a.risk_score)
                .map((f, i) => <FindingCard key={i} finding={f} />)}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
