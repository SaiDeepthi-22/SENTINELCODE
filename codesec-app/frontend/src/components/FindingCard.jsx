import React, { useState } from 'react'
import RiskBadge from './RiskBadge.jsx'

const SEVERITY_BAR = {
  CRITICAL: 'border-l-red-500',
  HIGH: 'border-l-orange-500',
  MEDIUM: 'border-l-amber-500',
  LOW: 'border-l-emerald-500',
}

export default function FindingCard({ finding }) {
  const [expanded, setExpanded] = useState(false)
  const barColor = SEVERITY_BAR[finding.risk_level] || SEVERITY_BAR.LOW

  return (
    <div className={`rounded-xl border border-white/10 border-l-4 ${barColor} bg-white/[0.03] p-4`}>
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <div className="flex items-center gap-2">
            <h4 className="font-display font-semibold text-white">{finding.vulnerability}</h4>
            <span className="rounded bg-white/10 px-2 py-0.5 text-[11px] font-mono text-slate-300">
              {finding.cwe}
            </span>
          </div>
          <p className="mt-1 text-xs text-slate-400">
            {finding.filename} &middot; line {finding.line_number} &middot; risk score {finding.risk_score.toFixed(2)}
          </p>
        </div>
        <RiskBadge level={finding.risk_level} />
      </div>

      <pre className="code-scroll mt-3 overflow-x-auto rounded-lg bg-black/40 px-3 py-2 text-xs text-red-300">
        {finding.line}
      </pre>

      <p className="mt-3 text-sm text-slate-300">
        <span className="font-semibold text-slate-100">Recommendation: </span>
        {finding.recommendation}
      </p>

      {(finding.ai_explanation || finding.secure_example) && (
        <div className="mt-2">
          <button
            onClick={() => setExpanded((v) => !v)}
            className="text-xs font-semibold text-accent-light hover:text-white"
          >
            {expanded ? 'Hide AI analysis ▲' : 'View AI-enriched analysis ▼'}
          </button>
          {expanded && (
            <div className="mt-3 space-y-3 rounded-lg border border-accent/20 bg-accent/5 p-3">
              {finding.ai_explanation && (
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wide text-accent-light">Explanation</p>
                  <p className="mt-1 text-sm text-slate-300">{finding.ai_explanation}</p>
                </div>
              )}
              {finding.ai_attack_scenario && (
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wide text-accent-light">Attack scenario</p>
                  <p className="mt-1 text-sm text-slate-300">{finding.ai_attack_scenario}</p>
                </div>
              )}
              {finding.secure_example && (
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wide text-accent-light">Secure code example</p>
                  <pre className="code-scroll mt-1 overflow-x-auto rounded-lg bg-black/40 px-3 py-2 text-xs text-emerald-300">
                    {finding.secure_example}
                  </pre>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
