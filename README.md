# SentinelCode — Intelligent Code Security Analysis Framework

A full-stack web application for automated vulnerability detection, risk
assessment, and security recommendation across source code in **any
programming language**. Built from the research notebook
*"Intelligent Code Security Analysis Framework"* and extended into a
production-shaped app with authentication, history, an admin console, and
an AI-powered security chatbot.

## Stack

| Layer     | Technology                     |
|-----------|---------------------------------|
| Frontend  | React 18 + Vite + Tailwind CSS |
| Backend   | Python + FastAPI                |
| Database  | SQLite3 (via SQLAlchemy)        |
| Auth      | JWT (python-jose) + bcrypt      |

## Features

- **Rule-based multi-language SAST engine** — 20 vulnerability classes
  (SQL Injection, Command Injection, XSS, Hardcoded Secrets, Weak
  Hash/Cipher, Path Traversal, Insecure Deserialization, Code Injection,
  Insecure Randomness, Open Redirect, Buffer Overflow, XXE, Insecure
  Cookies, Debug Mode, CORS Misconfiguration, NoSQL Injection, SSRF,
  Insecure File Permissions, CSRF) mapped to CWE IDs, detected via
  language-agnostic pattern matching — works on Python, Java,
  JavaScript/TypeScript, C/C++, PHP, Go, Ruby, C#, and more.
- **Risk scoring** — severity + exploitability + impact + confidence,
  producing a 0–10 risk score and LOW/MEDIUM/HIGH/CRITICAL level per
  finding and per scan.
- **Optional AI enrichment** — when an admin configures a Gemini or OpenAI
  key, the top findings from each scan are enriched with a natural
  language explanation, an attack scenario, and a secure code rewrite.
  Without a key, the app runs fully offline on static remediation
  guidance.
- **Security chatbot** — floating assistant available to every signed-in
  user, answering questions about specific findings or general security
  concepts. Falls back to a local knowledge base when no AI provider is
  configured.
- **Admin module** (constant credentials: `Admin` / `admin123`):
  - **API Integration** — configure the AI provider used for enrichment
    and chat.
  - **History** — browse every scan run by every user, filterable by
    username and risk level.
  - **User management** — activate, deactivate, or delete accounts.
- **User module** — sign up, sign in, paste or upload code for analysis,
  view personal scan history and full finding detail.

## Project structure

```
codesec-app/
├── backend/
│   ├── app/
│   │   ├── main.py            FastAPI app + router registration
│   │   ├── config.py          Settings incl. hardcoded admin creds
│   │   ├── database.py        SQLAlchemy engine/session
│   │   ├── models.py          ORM models (User, AnalysisHistory, ApiConfig, ChatMessage)
│   │   ├── schemas.py         Pydantic request/response models
│   │   ├── security.py        Password hashing + JWT helpers
│   │   ├── security_rules.py  Vulnerability rule set + risk scoring
│   │   ├── analyzer.py        Orchestrates detection + AI enrichment
│   │   ├── ai_provider.py     Gemini/OpenAI wrapper with safe fallback
│   │   ├── chatbot.py         Chatbot reply logic + offline knowledge base
│   │   ├── deps.py            Auth dependencies (current user / require admin)
│   │   └── routers/           auth, analysis, history, admin, chatbot
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── api/client.js      Axios instance with JWT header + 401 handling
    │   ├── context/AuthContext.jsx
    │   ├── components/        Navbar, Chatbot, FindingCard, RiskBadge, ProtectedRoute
    │   └── pages/              Landing, Login, Signup, UserDashboard, History,
    │                           HistoryDetail, AdminOverview, AdminApiIntegration,
    │                           AdminHistory, AdminUsers
    └── package.json
```

## Running locally

### 1. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The SQLite database file `codesec.db` is created automatically on first
run in the `backend/` directory. The API is served at
`http://localhost:8000`, with interactive docs at
`http://localhost:8000/docs`.

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The Vite dev server proxies `/api` requests
to the backend at `http://localhost:8000` (see `vite.config.js`).

### 3. Sign in

- **Admin:** username `Admin`, password `admin123` (constant, as specified).
- **User:** create an account from the Sign up page.

## Configuring AI enrichment (optional)

Sign in as Admin → **API Integration** → choose a provider (Gemini or
OpenAI), paste an API key, optionally set a model name, and enable it.
From then on, the top-risk findings in each new scan are enriched with an
AI-generated explanation, attack scenario, and secure code example, and
the chatbot will use the same provider for richer answers. Everything
works without this step too — the rule-based engine and a local
knowledge-base chatbot are always available.

> **Security note:** the research notebook this app was built from had a
> live-looking Gemini API key hardcoded in one cell. That key was **not**
> carried into this application — API keys here are always supplied by an
> admin at runtime and stored server-side, never committed to source. If
> that notebook key is real, revoke it.

## Notes on the detection engine

The scanner is intentionally a **line-based regex engine** rather than a
per-language AST parser, which is what lets one rule set generalize across
every supported language without writing a separate parser per language.
This mirrors the approach of the original research notebook (which used
Python's `ast`/`re` modules for a 7-rule Python-focused prototype); this
app keeps the same detection philosophy and risk-scoring formula
(`0.30·severity + 0.30·exploitability + 0.30·impact + 0.10·confidence×10`)
while broadening the rule set to 20 vulnerability classes and generalizing
the patterns for multi-language coverage.
