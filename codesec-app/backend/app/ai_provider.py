"""
Thin wrapper around external AI providers (Google Gemini / OpenAI) used for:
  1) Enriching rule-based findings with a natural-language explanation,
     attack scenario, and secure code suggestion.
  2) Powering the in-app chatbot.

The provider + API key are configured by the Admin from the "API
Integration" screen and stored in the `api_config` table. If no provider is
configured, or a call fails for any reason (bad key, network, quota), every
function here degrades gracefully and returns None so callers can fall back
to static/rule-based content. The app is fully usable with zero AI
configuration.
"""
import json
import logging
from typing import Optional

import requests
from sqlalchemy.orm import Session

from . import models

logger = logging.getLogger("ai_provider")

GEMINI_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
OPENAI_ENDPOINT = "https://api.openai.com/v1/chat/completions"

DEFAULT_GEMINI_MODEL = "gemini-1.5-flash"
DEFAULT_OPENAI_MODEL = "gpt-4o-mini"


def get_active_config(db: Session) -> Optional[models.ApiConfig]:
    cfg = db.query(models.ApiConfig).first()
    if cfg and cfg.is_enabled and cfg.provider != "none" and cfg.api_key:
        return cfg
    return None


def _call_gemini(cfg: models.ApiConfig, prompt: str) -> Optional[str]:
    model = cfg.model_name or DEFAULT_GEMINI_MODEL
    url = GEMINI_ENDPOINT.format(model=model, key=cfg.api_key)
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    try:
        resp = requests.post(url, json=payload, timeout=20)
        resp.raise_for_status()
        data = resp.json()
        candidates = data.get("candidates", [])
        if not candidates:
            return None
        parts = candidates[0].get("content", {}).get("parts", [])
        text = "".join(p.get("text", "") for p in parts)
        return text.strip() or None
    except Exception as exc:  # noqa: BLE001
        logger.warning("Gemini call failed: %s", exc)
        return None


def _call_openai(cfg: models.ApiConfig, prompt: str) -> Optional[str]:
    model = cfg.model_name or DEFAULT_OPENAI_MODEL
    headers = {"Authorization": f"Bearer {cfg.api_key}", "Content-Type": "application/json"}
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3,
    }
    try:
        resp = requests.post(OPENAI_ENDPOINT, headers=headers, json=payload, timeout=20)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()
    except Exception as exc:  # noqa: BLE001
        logger.warning("OpenAI call failed: %s", exc)
        return None


def call_ai(db: Session, prompt: str) -> Optional[str]:
    cfg = get_active_config(db)
    if not cfg:
        return None
    if cfg.provider == "gemini":
        return _call_gemini(cfg, prompt)
    if cfg.provider == "openai":
        return _call_openai(cfg, prompt)
    return None


def enrich_finding_with_ai(db: Session, finding: dict, surrounding_code: str) -> Optional[dict]:
    """Ask the configured AI provider to confirm & elaborate on a rule-based
    finding. Returns a dict with explanation/attack_scenario/secure_code or
    None if unavailable/failed."""
    prompt = f"""
You are a senior application security engineer. A static analysis rule
flagged the following potential vulnerability. Confirm or refute it, then
explain it briefly for a developer audience.

File: {finding['filename']}
Line: {finding['line_number']}
Rule-based detection: {finding['vulnerability']}
CWE: {finding['cwe']}
Vulnerable line: {finding['line']}
Surrounding code:
```
{surrounding_code}
```

Respond ONLY with strict JSON (no markdown fences, no preamble) with exactly
these fields:
{{"confirmed": true or false, "explanation": "...", "attack_scenario": "...", "secure_code": "..."}}
""".strip()

    raw = call_ai(db, prompt)
    if not raw:
        return None
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:]
    try:
        parsed = json.loads(cleaned)
        return parsed
    except Exception:  # noqa: BLE001
        # Model didn't return clean JSON; surface as plain explanation.
        return {"confirmed": True, "explanation": raw, "attack_scenario": "", "secure_code": ""}


def chatbot_reply(db: Session, message: str, context: Optional[str] = None) -> Optional[str]:
    prompt = (
        "You are a helpful application security assistant embedded in a code "
        "security analysis tool. Answer the user's question clearly and "
        "concisely, using security best-practice terminology (CWE/CVE where "
        "relevant). If code context from a scan is provided, use it to make "
        "the answer specific.\n\n"
    )
    if context:
        prompt += f"Scan context:\n{context}\n\n"
    prompt += f"User question: {message}\nAnswer:"
    return call_ai(db, prompt)
