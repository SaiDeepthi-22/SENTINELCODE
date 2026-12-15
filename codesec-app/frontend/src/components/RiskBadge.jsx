import React from 'react'

const STYLES = {
  CRITICAL: 'bg-red-500/15 text-red-400 border-red-500/40',
  HIGH: 'bg-orange-500/15 text-orange-400 border-orange-500/40',
  MEDIUM: 'bg-amber-500/15 text-amber-400 border-amber-500/40',
  LOW: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/40',
}

export default function RiskBadge({ level, className = '' }) {
  const style = STYLES[level] || STYLES.LOW
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-semibold ${style} ${className}`}
    >
      <span className="h-1.5 w-1.5 rounded-full bg-current" />
      {level}
    </span>
  )
}
