import React, { useEffect, useState } from 'react'
import api from '../api/client.js'

const PROVIDERS = [
  { value: 'none', label: 'None (rule-based only)' },
  { value: 'gemini', label: 'Google Gemini' },
  { value: 'openai', label: 'OpenAI' },
]

export default function AdminApiIntegration() {
  const [config, setConfig] = useState(null)
  const [form, setForm] = useState({ provider: 'none', api_key: '', model_name: '', is_enabled: false })
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState('')

  const load = () => {
    api.get('/admin/config').then(({ data }) => {
      setConfig(data)
      setForm({ provider: data.provider, api_key: '', model_name: data.model_name || '', is_enabled: data.is_enabled })
    })
  }

  useEffect(load, [])

  const handleSave = async (e) => {
    e.preventDefault()
    setSaving(true)
    setMessage('')
    try {
      await api.post('/admin/config', form)
      setMessage('Configuration saved.')
      load()
    } catch (err) {
      setMessage(err.response?.data?.detail || 'Could not save configuration.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="mx-auto max-w-3xl px-6 py-10">
      <h1 className="font-display text-2xl font-bold text-white">API Integration</h1>
      <p className="mt-1 text-sm text-slate-400">
        Connect an AI provider to enrich findings with detailed explanations, attack scenarios, and secure code
        rewrites — and to power the in-app chatbot. The rule-based scanner works fully without this.
      </p>

      {config && (
        <div className="mt-6 rounded-xl border border-white/10 bg-white/[0.03] px-4 py-3 text-sm text-slate-300">
          Current: <span className="font-semibold text-white">{config.provider}</span>
          {config.api_key_masked && <> &middot; key <span className="font-mono">{config.api_key_masked}</span></>}
          {' '}&middot; {config.is_enabled ? <span className="text-emerald-400">enabled</span> : <span className="text-slate-500">disabled</span>}
        </div>
      )}

      <form onSubmit={handleSave} className="mt-6 space-y-4 rounded-2xl border border-white/10 glass p-6">
        <div>
          <label className="text-xs font-medium text-slate-400">Provider</label>
          <select
            value={form.provider}
            onChange={(e) => setForm((f) => ({ ...f, provider: e.target.value }))}
            className="mt-1 w-full rounded-lg border border-white/10 bg-white/5 px-3 py-2.5 text-white focus:outline-none focus:border-accent/60"
          >
            {PROVIDERS.map((p) => <option key={p.value} value={p.value}>{p.label}</option>)}
          </select>
        </div>

        <div>
          <label className="text-xs font-medium text-slate-400">API key</label>
          <input
            type="password"
            value={form.api_key}
            onChange={(e) => setForm((f) => ({ ...f, api_key: e.target.value }))}
            placeholder="Leave blank to keep the current key"
            className="mt-1 w-full rounded-lg border border-white/10 bg-white/5 px-3 py-2.5 text-white placeholder:text-slate-500 focus:outline-none focus:border-accent/60"
          />
        </div>

        <div>
          <label className="text-xs font-medium text-slate-400">Model name (optional)</label>
          <input
            value={form.model_name}
            onChange={(e) => setForm((f) => ({ ...f, model_name: e.target.value }))}
            placeholder={form.provider === 'gemini' ? 'gemini-1.5-flash' : 'gpt-4o-mini'}
            className="mt-1 w-full rounded-lg border border-white/10 bg-white/5 px-3 py-2.5 text-white placeholder:text-slate-500 focus:outline-none focus:border-accent/60"
          />
        </div>

        <label className="flex items-center gap-2 text-sm text-slate-300">
          <input
            type="checkbox"
            checked={form.is_enabled}
            onChange={(e) => setForm((f) => ({ ...f, is_enabled: e.target.checked }))}
            className="accent-accent"
          />
          Enable AI-powered enrichment &amp; chatbot
        </label>

        {message && <p className="text-sm text-accent-light">{message}</p>}

        <button
          type="submit"
          disabled={saving}
          className="w-full rounded-lg bg-accent px-4 py-2.5 text-sm font-semibold text-white hover:bg-accent-dark disabled:opacity-50"
        >
          {saving ? 'Saving…' : 'Save configuration'}
        </button>
      </form>
    </div>
  )
}
