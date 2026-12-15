"""
Local, offline knowledge base for the security chatbot. Used whenever no AI
provider is configured (or a live call fails), so the chatbot always answers
something useful about common vulnerability classes, this tool's workflow,
and how to fix findings — without requiring any external API key.
"""
import re
from sqlalchemy.orm import Session

from . import ai_provider
from . import security_rules as sr

KNOWLEDGE_BASE = [
    (r"sql\s*inject", "SQL Injection (CWE-89) happens when untrusted input is concatenated into a SQL query. "
                       "Fix: use parameterized queries / prepared statements or an ORM, never string concatenation."),
    (r"command\s*inject|os\.system|shell", "OS Command Injection (CWE-78) occurs when user input reaches a shell "
                                             "command. Fix: avoid shell=True, use argument lists, and allow-list input."),
    (r"\bxss\b|cross[- ]site scripting", "Cross-Site Scripting (CWE-79) lets attackers inject scripts into pages "
                                          "viewed by other users. Fix: escape/encode output, use templating auto-escaping, and set a CSP."),
    (r"hardcod|secret|api[_ ]?key|password", "Hardcoded secrets (CWE-798) in source code can leak via version "
                                              "control or build artifacts. Fix: move secrets to environment variables or a secrets manager."),
    (r"md5|sha1|weak hash|hashing", "MD5/SHA-1 (CWE-328) are cryptographically broken for security use. "
                                     "Fix: use SHA-256+ for integrity and bcrypt/argon2/scrypt for passwords."),
    (r"path traversal|directory traversal", "Path Traversal (CWE-22) lets an attacker read/write files outside an "
                                             "intended directory using '../' sequences. Fix: validate and normalize paths against an allow-list."),
    (r"deserializ|pickle|yaml\.load", "Insecure Deserialization (CWE-502) can lead to remote code execution when "
                                       "untrusted data is unpickled/deserialized. Fix: use JSON, or safe loaders like yaml.safe_load."),
    (r"\beval\b|\bexec\b|code inject", "Code Injection via eval/exec (CWE-95) executes attacker-controlled code. "
                                        "Fix: avoid eval/exec on external input; use safe parsers/dispatch tables instead."),
    (r"csrf", "CSRF (CWE-352) tricks a logged-in user's browser into making unwanted requests. "
              "Fix: use anti-CSRF tokens and SameSite cookies on state-changing requests."),
    (r"cors", "An overly permissive CORS policy (CWE-942) using '*' can expose APIs to any origin. "
              "Fix: allow-list specific trusted origins, especially when credentials are involved."),
    (r"ssrf", "Server-Side Request Forgery (CWE-918) tricks the server into making requests to internal/attacker "
              "chosen destinations. Fix: validate/allow-list outbound destinations and block internal IP ranges."),
    (r"risk score|risk level|how.*calculat", "Risk score = 0.30*severity + 0.30*exploitability + 0.30*impact + "
                                              "0.10*(confidence*10), each on a 0-10 scale. Levels: >=8.5 CRITICAL, >=7 HIGH, >=4 MEDIUM, else LOW."),
    (r"language|support.*language|which languages", "The scanner uses language-agnostic pattern matching, so it "
                                                       "works across Python, Java, JavaScript/TypeScript, C/C++, PHP, Go, Ruby, C#, and more."),
    (r"how.*use|how.*work|what.*this (tool|app|do)", "Paste or upload your source code on the Analyze page. The tool "
                                                        "scans it for known vulnerability patterns, scores the risk, and gives remediation guidance for each finding."),
]

FALLBACK_REPLY = (
    "I can help explain security findings such as SQL Injection, XSS, Command Injection, hardcoded secrets, "
    "weak hashing, path traversal, insecure deserialization, CSRF, SSRF, and more — just ask about a specific "
    "vulnerability or CWE. For deeper, AI-generated explanations tailored to your exact code, ask your admin to "
    "configure an AI provider (Gemini or OpenAI) under Admin -> API Integration."
)


def knowledge_base_reply(message: str) -> str:
    msg = message.lower()
    for pattern, answer in KNOWLEDGE_BASE:
        if re.search(pattern, msg):
            return answer
    return FALLBACK_REPLY


def get_reply(db: Session, message: str, context: str = None) -> tuple[str, str]:
    """Returns (reply, source) where source is 'ai' or 'knowledge_base'."""
    ai_reply = ai_provider.chatbot_reply(db, message, context)
    if ai_reply:
        return ai_reply, "ai"
    return knowledge_base_reply(message), "knowledge_base"
