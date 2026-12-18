<div align="center">

# SentinelCode

### AN INTELLIGENT MULTI-LANGUAGE CODE SECURITY ANALYSIS FRAMEWORK FOR AUTOMATED VULNERABILITY DETECTION, RISK ASSESSMENT, AND AI-DRIVEN SECURITY RECOMMENDATIONS

**Detect vulnerabilities. Score the risk. Fix them faster, in any programming language.**

![React](https://img.shields.io/badge/React_18-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![Tailwind](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

</div>

---

## Overview

**SentinelCode** is a full-stack web application for automated **vulnerability detection, risk assessment, and security recommendations** across source code in **any programming language**.

It started as a research notebook, *"Intelligent Code Security Analysis Framework"*, and has been extended into a production-shaped app with authentication, scan history, an admin console, and an AI-powered security chatbot.

> **Works fully offline.** AI features are optional. Without an API key, SentinelCode falls back to its rule-based engine and a local knowledge base.

---

## Features

### Multi-Language SAST Engine
Detects **20 vulnerability classes** mapped to **CWE IDs** using language-agnostic pattern matching. It works on Python, Java, JavaScript/TypeScript, C/C++, PHP, Go, Ruby, C#, and more.

<details>
<summary><b>View all 20 vulnerability classes</b></summary>

| | | |
|---|---|---|
| SQL Injection | Command Injection | Cross-Site Scripting (XSS) |
| Hardcoded Secrets | Weak Hash / Cipher | Path Traversal |
| Insecure Deserialization | Code Injection | Insecure Randomness |
| Open Redirect | Buffer Overflow | XXE |
| Insecure Cookies | Debug Mode | CORS Misconfiguration |
| NoSQL Injection | SSRF | Insecure File Permissions |
| CSRF | | |

</details>

### Risk Scoring
Each finding, and each scan overall, gets a **0–10 risk score** and a level of 🟢 LOW, 🟡 MEDIUM, 🟠 HIGH, or 🔴 CRITICAL. The score combines severity, exploitability, impact, and confidence.

### Optional AI Enrichment
When an admin configures a **Gemini** or **OpenAI** key, the top findings in each scan are enriched with:
- A plain-language explanation
- An attack scenario
- A secure code rewrite

### Security Chatbot
A floating assistant for every signed-in user. Ask about specific findings or general security concepts. It falls back to a local knowledge base when no AI provider is configured.

### Role-Based Modules

| User Module | Admin Module |
|---|---|
| Sign up and sign in | **API Integration:** configure the AI provider for enrichment and chat |
| Paste or upload code for analysis | **History:** browse all scans, filter by username and risk level |
| Personal scan history | **User management:** activate, deactivate, or delete accounts |
| Full finding details | |

---

## Tech Stack

| Layer | Technology |
|:------|:-----------|
| **Frontend** | React 18 + Vite + Tailwind CSS |
| **Backend** | Python + FastAPI |
| **Database** | SQLite3 (via SQLAlchemy) |
| **Auth** | JWT (python-jose) + bcrypt |

---

## Project Structure

```
codesec-app/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI app + router registration
│   │   ├── config.py          # Settings incl. hardcoded admin creds
│   │   ├── database.py        # SQLAlchemy engine/session
│   │   ├── models.py          # ORM models (User, AnalysisHistory, ApiConfig, ChatMessage)
│   │   ├── schemas.py         # Pydantic request/response models
│   │   ├── security.py        # Password hashing + JWT helpers
│   │   ├── security_rules.py  # Vulnerability rule set + risk scoring
│   │   ├── analyzer.py        # Orchestrates detection + AI enrichment
│   │   ├── ai_provider.py     # Gemini/OpenAI wrapper with safe fallback
│   │   ├── chatbot.py         # Chatbot reply logic + offline knowledge base
│   │   ├── deps.py            # Auth dependencies (current user / require admin)
│   │   └── routers/           # auth, analysis, history, admin, chatbot
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── api/client.js      # Axios instance with JWT header + 401 handling
    │   ├── context/AuthContext.jsx
    │   ├── components/        # Navbar, Chatbot, FindingCard, RiskBadge, ProtectedRoute
    │   └── pages/             # Landing, Login, Signup, UserDashboard, History,
    │                          # HistoryDetail, AdminOverview, AdminApiIntegration,
    │                          # AdminHistory, AdminUsers
    └── package.json
```

---

## Getting Started

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

- The SQLite database `codesec.db` is created automatically on first run in `backend/`.
- API: `http://localhost:8000`
- Interactive docs: `http://localhost:8000/docs`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**. The Vite dev server proxies `/api` requests to the backend at `http://localhost:8000` (see `vite.config.js`).

### Sign In

| Role | Credentials |
|:-----|:------------|
| **Admin** | Username: `Admin` · Password: `admin123` *(constant, as specified)* |
| **User** | Create an account from the **Sign up** page |

---

## Configuring AI Enrichment *(optional)*

1. Sign in as **Admin** and open **API Integration**.
2. Choose a provider: **Gemini** or **OpenAI**.
3. Paste your API key and optionally set a model name.
4. Enable it.

From then on, the top-risk findings in each new scan get an AI-generated explanation, attack scenario, and secure code example, and the chatbot uses the same provider for richer answers.

> Everything still works without this step. The rule-based engine and the local chatbot are always available.

> **Security note:** the research notebook this app was built from had a live-looking Gemini API key hardcoded in one cell. That key was **not** carried into this application. API keys here are always supplied by an admin at runtime and stored server-side, never committed to source. **If that notebook key is real, revoke it.**

---

## How the Detection Engine Works

The scanner is intentionally a **line-based regex engine** rather than a per-language AST parser. That is what lets a single rule set generalize across every supported language without writing a separate parser for each.

This mirrors the original research notebook, which used Python's `ast`/`re` modules for a 7-rule Python-focused prototype. This app keeps the same detection philosophy and risk formula while broadening the rule set to **20 vulnerability classes** with multi-language patterns.

### Risk Score Formula

```
risk = 0.30 × severity + 0.30 × exploitability + 0.30 × impact + 0.10 × (confidence × 10)
```

| Factor | Weight |
|:-------|:------:|
| Severity | 30% |
| Exploitability | 30% |
| Impact | 30% |
| Confidence (×10) | 10% |

---

<div align="center">

**Built to make secure coding easier for everyone** 🛡️

⭐ If you find this project useful, consider giving it a star!

</div>
