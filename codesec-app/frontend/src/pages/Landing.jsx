import React from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext.jsx'

const RULE_PREVIEW = [
  { name: 'SQL Injection', cwe: 'CWE-89' },
  { name: 'OS Command Injection', cwe: 'CWE-78' },
  { name: 'Cross-Site Scripting', cwe: 'CWE-79' },
  { name: 'Hardcoded Secrets', cwe: 'CWE-798' },
  { name: 'Weak Cryptographic Hash', cwe: 'CWE-328' },
  { name: 'Insecure Deserialization', cwe: 'CWE-502' },
]

export default function Landing() {
  const { isAuthenticated, isAdmin } = useAuth()
  const primaryTo = isAuthenticated ? (isAdmin ? '/admin' : '/dashboard') : '/signup'
  const primaryLabel = isAuthenticated ? 'Go to dashboard' : 'Start analyzing for free'

  return (
    <div className="mx-auto max-w-6xl px-6 py-16">
      <section className="grid gap-12 md:grid-cols-2 items-center">
        <div>
          <span className="inline-block rounded-full border border-accent/30 bg-accent/10 px-3 py-1 text-xs font-medium text-accent-light">
            Multi-language static analysis
          </span>
          <h1 className="mt-5 font-display text-4xl font-bold leading-tight text-white sm:text-5xl">
            Find the vulnerability<br />before it finds you.
          </h1>
          <p className="mt-4 max-w-lg text-slate-400">
            SentinelCode scans source code in any language for known vulnerability
            patterns, scores each finding for exploitability and impact, and
            hands you a concrete fix — enriched with AI explanations when you
            need to understand exactly how an attacker would use it.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link
              to={primaryTo}
              className="rounded-lg bg-accent px-5 py-3 text-sm font-semibold text-white hover:bg-accent-dark transition-colors"
            >
              {primaryLabel}
            </Link>
            {!isAuthenticated && (
              <Link
                to="/login"
                className="rounded-lg border border-white/15 px-5 py-3 text-sm font-semibold text-slate-200 hover:border-white/30"
              >
                Sign in
              </Link>
            )}
          </div>
        </div>

        <div className="rounded-2xl border border-white/10 glass p-5 shadow-glow">
          <div className="flex items-center gap-2 border-b border-white/10 pb-3">
            <span className="h-3 w-3 rounded-full bg-red-500/70" />
            <span className="h-3 w-3 rounded-full bg-amber-500/70" />
            <span className="h-3 w-3 rounded-full bg-emerald-500/70" />
            <span className="ml-2 text-xs text-slate-500 font-mono">config.py — scan result</span>
          </div>
          <pre className="code-scroll mt-3 text-xs leading-relaxed text-slate-300 overflow-x-auto">
{`DATABASE_PASSWORD = "admin123"
API_KEY = "sk_test_123456789"

query = "SELECT * FROM users WHERE id=" + user_id
cursor.execute(query)`}
          </pre>
          <div className="mt-4 space-y-2">
            <div className="flex items-center justify-between rounded-lg bg-red-500/10 border border-red-500/30 px-3 py-2 text-xs">
              <span className="text-red-300">Hardcoded Secret · CWE-798</span>
              <span className="font-mono text-red-400">HIGH</span>
            </div>
            <div className="flex items-center justify-between rounded-lg bg-orange-500/10 border border-orange-500/30 px-3 py-2 text-xs">
              <span className="text-orange-300">SQL Injection · CWE-89</span>
              <span className="font-mono text-orange-400">HIGH</span>
            </div>
          </div>
        </div>
      </section>

      <section className="mt-20">
        <h2 className="font-display text-xl font-bold text-white">Detects vulnerability classes including</h2>
        <div className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-3">
          {RULE_PREVIEW.map((r) => (
            <div key={r.cwe} className="rounded-xl border border-white/10 bg-white/[0.03] px-4 py-3">
              <p className="text-sm font-semibold text-white">{r.name}</p>
              <p className="text-xs font-mono text-slate-500">{r.cwe}</p>
            </div>
          ))}
        </div>
        <p className="mt-4 text-sm text-slate-500">
          …plus insecure deserialization, path traversal, SSRF, XXE, weak ciphers, CORS misconfiguration, and more —
          across Python, Java, JavaScript/TypeScript, C/C++, PHP, Go, Ruby, C#, and other languages.
        </p>
      </section>
    </div>
  )
}
