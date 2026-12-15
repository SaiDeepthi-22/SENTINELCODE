import React, { useState, useRef, useEffect } from 'react'
import api from '../api/client.js'

const SUGGESTIONS = [
  'What is SQL Injection?',
  'How is the risk score calculated?',
  'How do I fix a hardcoded secret?',
  'Which languages are supported?',
]

export default function Chatbot({ context }) {
  const [open, setOpen] = useState(false)
  const [messages, setMessages] = useState([
    { role: 'assistant', content: "Hi! I'm the SentinelCode assistant. Ask me about any vulnerability, CWE, or how a finding was scored." },
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const scrollRef = useRef(null)

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight
    }
  }, [messages, open])

  const send = async (text) => {
    const message = (text ?? input).trim()
    if (!message || loading) return
    setMessages((m) => [...m, { role: 'user', content: message }])
    setInput('')
    setLoading(true)
    try {
      const { data } = await api.post('/chatbot', { message, context })
      setMessages((m) => [...m, { role: 'assistant', content: data.reply, source: data.source }])
    } catch (err) {
      setMessages((m) => [
        ...m,
        { role: 'assistant', content: 'Sorry, I could not reach the assistant service. Please try again.' },
      ])
    } finally {
      setLoading(false)
    }
  }

  return (
    <>
      <button
        onClick={() => setOpen((v) => !v)}
        className="fixed bottom-6 right-6 z-50 flex h-14 w-14 items-center justify-center rounded-full bg-accent text-white shadow-glow pulse-glow hover:bg-accent-dark transition-colors"
        aria-label="Open security assistant"
      >
        {open ? (
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none"><path d="M6 6L18 18M18 6L6 18" stroke="white" strokeWidth="2" strokeLinecap="round" /></svg>
        ) : (
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
            <path d="M4 12a8 8 0 1 1 3.2 6.4L4 20l1.1-3.4A8 8 0 0 1 4 12Z" stroke="white" strokeWidth="1.8" fill="none" />
            <circle cx="9" cy="12" r="1" fill="white" /><circle cx="12" cy="12" r="1" fill="white" /><circle cx="15" cy="12" r="1" fill="white" />
          </svg>
        )}
      </button>

      {open && (
        <div className="fixed bottom-24 right-6 z-50 flex h-[32rem] w-[22rem] flex-col overflow-hidden rounded-2xl border border-white/10 glass shadow-2xl">
          <div className="flex items-center justify-between border-b border-white/10 px-4 py-3">
            <div>
              <p className="font-display text-sm font-bold text-white">Security Assistant</p>
              <p className="text-xs text-slate-400">Ask about any finding or vulnerability class</p>
            </div>
            <span className="h-2 w-2 rounded-full bg-emerald-400" />
          </div>

          <div ref={scrollRef} className="flex-1 space-y-3 overflow-y-auto px-4 py-3">
            {messages.map((m, i) => (
              <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div
                  className={`max-w-[85%] rounded-xl px-3 py-2 text-sm leading-relaxed ${
                    m.role === 'user'
                      ? 'bg-accent text-white'
                      : 'bg-white/5 text-slate-200 border border-white/10'
                  }`}
                >
                  {m.content}
                </div>
              </div>
            ))}
            {loading && (
              <div className="flex justify-start">
                <div className="rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-sm text-slate-400">
                  Thinking…
                </div>
              </div>
            )}
          </div>

          {messages.length < 2 && (
            <div className="flex flex-wrap gap-1.5 px-4 pb-2">
              {SUGGESTIONS.map((s) => (
                <button
                  key={s}
                  onClick={() => send(s)}
                  className="rounded-full border border-white/10 px-2.5 py-1 text-[11px] text-slate-300 hover:border-accent/50 hover:text-white"
                >
                  {s}
                </button>
              ))}
            </div>
          )}

          <form
            onSubmit={(e) => { e.preventDefault(); send() }}
            className="flex items-center gap-2 border-t border-white/10 p-3"
          >
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask a security question…"
              className="flex-1 rounded-lg bg-white/5 border border-white/10 px-3 py-2 text-sm text-white placeholder:text-slate-500 focus:outline-none focus:border-accent/60"
            />
            <button
              type="submit"
              disabled={loading}
              className="rounded-lg bg-accent px-3 py-2 text-sm font-semibold text-white hover:bg-accent-dark disabled:opacity-50"
            >
              Send
            </button>
          </form>
        </div>
      )}
    </>
  )
}
