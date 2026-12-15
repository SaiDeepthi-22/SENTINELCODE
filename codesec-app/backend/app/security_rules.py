"""
Rule-based Static Application Security Testing (SAST) engine.

This module is a language-agnostic, line-based regex detector. The original
research notebook ("Intelligent Code Security Analysis Framework") used a set
of 7 core rules against Python-style code. Here that rule-set is preserved
and extended so the same engine works across ANY programming language
(Python, Java, JavaScript/TypeScript, C/C++, PHP, Go, Ruby, C#, etc.),
since vulnerable patterns such as string concatenation into a query, use of
`eval`, weak hashing, hardcoded secrets, etc. show up as recognizable text
patterns regardless of the host language.
"""
import re

# --------------------------------------------------------------------------
# Severity -> base numeric score used in risk formula
# --------------------------------------------------------------------------
SEVERITY_SCORE = {"LOW": 2, "MEDIUM": 5, "HIGH": 8, "CRITICAL": 10}

# Exploitability / Impact per CWE (0-10). Defaults to 5 if not listed.
EXPLOITABILITY = {
    "CWE-89": 9, "CWE-78": 10, "CWE-79": 7, "CWE-798": 7, "CWE-328": 5,
    "CWE-22": 8, "CWE-502": 9, "CWE-95": 9, "CWE-330": 4, "CWE-601": 6,
    "CWE-120": 7, "CWE-611": 7, "CWE-614": 5, "CWE-489": 3, "CWE-942": 6,
    "CWE-90": 8, "CWE-943": 8, "CWE-327": 6, "CWE-918": 8, "CWE-732": 5,
    "CWE-134": 6, "CWE-352": 6, "CWE-798-JWT": 8,
}
IMPACT = {
    "CWE-89": 9, "CWE-78": 10, "CWE-79": 7, "CWE-798": 8, "CWE-328": 6,
    "CWE-22": 8, "CWE-502": 9, "CWE-95": 9, "CWE-330": 5, "CWE-601": 5,
    "CWE-120": 8, "CWE-611": 7, "CWE-614": 5, "CWE-489": 4, "CWE-942": 6,
    "CWE-90": 8, "CWE-943": 8, "CWE-327": 6, "CWE-918": 8, "CWE-732": 6,
    "CWE-134": 6, "CWE-352": 6,
}

DEFAULT_CONFIDENCE = 0.85

# --------------------------------------------------------------------------
# Rule set. Each pattern is a raw regex, matched per-line, case-insensitive.
# Patterns are intentionally broad (text-pattern based) so they generalize
# across languages instead of requiring a per-language AST parser.
# --------------------------------------------------------------------------
SECURITY_RULES = [
    {
        "id": "SQL_INJECTION", "name": "SQL Injection", "cwe": "CWE-89", "severity": "HIGH",
        "patterns": [
            r'execute\s*\(\s*[a-zA-Z_][a-zA-Z0-9_.]*\s*\)',
            r'execute\s*\(\s*["\'].*[\'"]?\s*\+',
            r'(SELECT|INSERT|UPDATE|DELETE)\s+.*\+\s*[a-zA-Z_]',
            r'(SELECT|INSERT|UPDATE|DELETE)\b.*(\$\{|#\{|%s|\{0\}|\{\})',
            r'query\s*=\s*["\'].*(SELECT|INSERT|UPDATE|DELETE)',
            r'createQuery\s*\(.*\+',
            r'\$_(GET|POST|REQUEST)\s*\[.*\]\s*.*(SELECT|query)',
            r'mysqli?_query\s*\(.*\$',
        ],
    },
    {
        "id": "COMMAND_INJECTION", "name": "OS Command Injection", "cwe": "CWE-78", "severity": "CRITICAL",
        "patterns": [
            r'subprocess\.[a-zA-Z_]+\s*\(',
            r'os\.system\s*\(',
            r'os\.popen\s*\(',
            r'shell\s*=\s*True',
            r'Runtime\.getRuntime\(\)\.exec\s*\(',
            r'ProcessBuilder\s*\(',
            r'exec\s*\(.*\+',
            r'system\s*\(.*\$',
            r'popen\s*\(',
            r'child_process\.(exec|spawn)\s*\(',
            r'shell_exec\s*\(',
        ],
    },
    {
        "id": "XSS", "name": "Cross-Site Scripting", "cwe": "CWE-79", "severity": "HIGH",
        "patterns": [
            r'<.*>\s*\+',
            r'innerHTML\s*=',
            r'outerHTML\s*=',
            r'document\.write\s*\(',
            r'dangerouslySetInnerHTML',
            r'request\.(args|form|GET|POST).*return',
            r'render_template_string\s*\(',
            r'v-html\s*=',
            r'\.html\s*\(\s*[a-zA-Z_]',
        ],
    },
    {
        "id": "HARDCODED_SECRET", "name": "Hardcoded Secret / Credential", "cwe": "CWE-798", "severity": "HIGH",
        "patterns": [
            r'(PASSWORD|PASSWD|PWD)\s*[:=]\s*["\']',
            r'(API_KEY|APIKEY)\s*[:=]\s*["\']',
            r'(SECRET_KEY|SECRET)\s*[:=]\s*["\']',
            r'(ACCESS_TOKEN|AUTH_TOKEN|TOKEN)\s*[:=]\s*["\']',
            r'(AWS_ACCESS_KEY_ID|AWS_SECRET_ACCESS_KEY)\s*[:=]\s*["\']',
            r'private_key\s*[:=]\s*["\']-----BEGIN',
            r'Bearer\s+[A-Za-z0-9\-_\.]{20,}',
            r'mongodb(\+srv)?:\/\/[^:]+:[^@]+@',
        ],
    },
    {
        "id": "WEAK_HASH", "name": "Weak Cryptographic Hash", "cwe": "CWE-328", "severity": "MEDIUM",
        "patterns": [
            r'hashlib\.md5', r'hashlib\.sha1',
            r'MessageDigest\.getInstance\s*\(\s*["\'](MD5|SHA-?1)["\']',
            r'MD5\.Create\s*\(', r'CryptoJS\.MD5', r'md5\s*\(',
        ],
    },
    {
        "id": "WEAK_CIPHER", "name": "Weak / Broken Cipher", "cwe": "CWE-327", "severity": "MEDIUM",
        "patterns": [
            r'DES\.new\(', r'ARC4\.new\(', r'Cipher\.getInstance\s*\(\s*["\'](DES|RC4|AES/ECB)',
            r'algorithm\s*[:=]\s*["\'](DES|RC4)["\']',
        ],
    },
    {
        "id": "PATH_TRAVERSAL", "name": "Path Traversal", "cwe": "CWE-22", "severity": "HIGH",
        "patterns": [
            r'open\s*\(.*request\.',
            r'os\.path\.join\s*\(.*request\.',
            r'new\s+File\s*\(.*request\.',
            r'fs\.(readFile|writeFile|readFileSync|writeFileSync)\s*\(.*req\.',
            r'\.\.[\\/]{1,2}\.\.[\\/]',
        ],
    },
    {
        "id": "INSECURE_DESERIALIZATION", "name": "Insecure Deserialization", "cwe": "CWE-502", "severity": "HIGH",
        "patterns": [
            r'pickle\.loads?\s*\(', r'yaml\.load\s*\((?!.*Loader=)',
            r'ObjectInputStream', r'unserialize\s*\(', r'Marshal\.load',
        ],
    },
    {
        "id": "CODE_INJECTION_EVAL", "name": "Code Injection via eval/exec", "cwe": "CWE-95", "severity": "CRITICAL",
        "patterns": [
            r'\beval\s*\(', r'\bexec\s*\(\s*[a-zA-Z_]', r'new\s+Function\s*\(',
            r'setTimeout\s*\(\s*["\']', r'setInterval\s*\(\s*["\']',
        ],
    },
    {
        "id": "INSECURE_RANDOM", "name": "Use of Insecure Randomness", "cwe": "CWE-330", "severity": "LOW",
        "patterns": [
            r'Math\.random\s*\(\s*\)', r'random\.random\s*\(\s*\)',
            r'new\s+Random\s*\(\s*\)', r'\brand\s*\(\s*\)',
        ],
    },
    {
        "id": "OPEN_REDIRECT", "name": "Open Redirect / Untrusted URL", "cwe": "CWE-601", "severity": "MEDIUM",
        "patterns": [
            r'redirect\s*\(\s*request\.', r'response\.sendRedirect\s*\(\s*request\.',
            r'window\.location\s*=\s*.*(location\.search|params)',
        ],
    },
    {
        "id": "BUFFER_OVERFLOW", "name": "Potential Buffer Overflow", "cwe": "CWE-120", "severity": "HIGH",
        "patterns": [
            r'\bstrcpy\s*\(', r'\bstrcat\s*\(', r'\bgets\s*\(', r'\bsprintf\s*\(',
            r'\bmemcpy\s*\(.*strlen',
        ],
    },
    {
        "id": "XXE", "name": "XML External Entity (XXE)", "cwe": "CWE-611", "severity": "HIGH",
        "patterns": [
            r'DocumentBuilderFactory\.newInstance\s*\(\s*\)(?!.*disallow-doctype)',
            r'XMLInputFactory\.newInstance\s*\(\s*\)',
            r'etree\.parse\s*\(.*resolve_entities\s*=\s*True',
            r'libxml_disable_entity_loader\s*\(\s*false',
        ],
    },
    {
        "id": "INSECURE_COOKIE", "name": "Insecure Cookie Configuration", "cwe": "CWE-614", "severity": "MEDIUM",
        "patterns": [
            r'document\.cookie\s*=', r'set_cookie\s*\((?!.*secure).*\)',
            r'httponly\s*=\s*False', r'secure\s*=\s*False',
        ],
    },
    {
        "id": "DEBUG_MODE_ENABLED", "name": "Debug Mode Enabled in Production", "cwe": "CWE-489", "severity": "LOW",
        "patterns": [
            r'DEBUG\s*=\s*True', r'app\.run\s*\(.*debug\s*=\s*True',
            r'app\.debug\s*=\s*True', r'FlaskEnv\s*=\s*["\']development',
        ],
    },
    {
        "id": "CORS_WILDCARD", "name": "Overly Permissive CORS", "cwe": "CWE-942", "severity": "MEDIUM",
        "patterns": [
            r'Access-Control-Allow-Origin[\'"]?\s*[:=]\s*[\'"]\*',
            r'CORS\s*\(.*origins\s*=\s*[\'"]\*',
            r'cors\(\{\s*origin\s*:\s*[\'"]\*',
        ],
    },
    {
        "id": "NOSQL_INJECTION", "name": "NoSQL Injection", "cwe": "CWE-943", "severity": "HIGH",
        "patterns": [
            r'\$where\s*[:=]', r'db\.eval\s*\(', r'find\s*\(\s*\{.*req\.(body|query|params)',
        ],
    },
    {
        "id": "SSRF", "name": "Server-Side Request Forgery", "cwe": "CWE-918", "severity": "HIGH",
        "patterns": [
            r'requests\.(get|post)\s*\(\s*(request\.|req\.)',
            r'urlopen\s*\(\s*(request\.|req\.)',
            r'axios\.(get|post)\s*\(\s*req\.',
            r'http\.request\s*\(\s*req\.',
        ],
    },
    {
        "id": "INSECURE_FILE_PERMISSIONS", "name": "Insecure File Permissions", "cwe": "CWE-732", "severity": "MEDIUM",
        "patterns": [
            r'chmod\s*\(.*0o?777', r'os\.chmod\s*\(.*0o777', r'chmod\s+777',
        ],
    },
    {
        "id": "CSRF_MISSING", "name": "Potential Missing CSRF Protection", "cwe": "CWE-352", "severity": "MEDIUM",
        "patterns": [
            r'csrf_exempt', r'@CrossOrigin(?!.*csrf)', r'csrf\s*[:=]\s*False',
        ],
    },
]

RULES_BY_ID = {r["id"]: r for r in SECURITY_RULES}

# --------------------------------------------------------------------------
# Static remediation templates (used when no AI provider is configured, and
# always shown as a baseline alongside any AI-generated explanation).
# --------------------------------------------------------------------------
RECOMMENDATIONS = {
    "SQL_INJECTION": "Use parameterized queries / prepared statements (e.g. cursor.execute(query, params)) "
                      "or an ORM. Never build SQL by concatenating or formatting user input directly into a query string.",
    "COMMAND_INJECTION": "Avoid shell=True and raw string concatenation into shell commands. Use subprocess with a "
                          "list of arguments, validate/allow-list input, and prefer language APIs over shelling out.",
    "XSS": "Escape/encode all user-controlled output before rendering to HTML. Use templating engines' auto-escaping, "
           "avoid innerHTML/document.write with untrusted data, and apply a strict Content-Security-Policy.",
    "HARDCODED_SECRET": "Remove secrets from source code. Load them from environment variables or a secret manager "
                         "(AWS Secrets Manager, HashiCorp Vault, Azure Key Vault) and add config files to .gitignore.",
    "WEAK_HASH": "Do not use MD5/SHA1 for security purposes. Use SHA-256/512 for integrity, and bcrypt/argon2/scrypt "
                 "(with per-user salt) for password hashing.",
    "WEAK_CIPHER": "Avoid DES/RC4/ECB. Use modern authenticated encryption such as AES-256-GCM or ChaCha20-Poly1305.",
    "PATH_TRAVERSAL": "Validate and normalize file paths, reject '..' sequences, and restrict access to an allow-listed "
                       "base directory before opening any user-influenced file path.",
    "INSECURE_DESERIALIZATION": "Never deserialize untrusted data with pickle/yaml.load/unserialize. Use safe formats "
                                 "(JSON) or safe loaders (yaml.safe_load) and verify data integrity/signatures.",
    "CODE_INJECTION_EVAL": "Avoid eval/exec/new Function on any input that could be influenced by a user. Use safer "
                            "alternatives such as JSON parsing, ast.literal_eval, or explicit dispatch tables.",
    "INSECURE_RANDOM": "Use a cryptographically secure random generator (secrets module in Python, "
                        "crypto.randomBytes in Node, SecureRandom in Java) for tokens, keys, or session identifiers.",
    "OPEN_REDIRECT": "Validate redirect targets against an allow-list of internal paths/domains instead of trusting "
                      "user-supplied URLs directly.",
    "BUFFER_OVERFLOW": "Replace unsafe C functions (strcpy, strcat, gets, sprintf) with bounded equivalents "
                        "(strncpy, snprintf, fgets) and validate buffer sizes.",
    "XXE": "Disable external entity resolution and DTD processing on all XML parsers before parsing untrusted XML.",
    "INSECURE_COOKIE": "Set Secure, HttpOnly, and SameSite attributes on all session/auth cookies.",
    "DEBUG_MODE_ENABLED": "Disable debug mode in production deployments; it can leak stack traces, source code, "
                           "and allow remote code execution via interactive debuggers.",
    "CORS_WILDCARD": "Restrict Access-Control-Allow-Origin to a specific allow-listed set of trusted origins instead "
                      "of using '*', especially when credentials are allowed.",
    "NOSQL_INJECTION": "Validate and sanitize user input used in NoSQL queries; avoid passing raw user objects into "
                        "query operators like $where, and use parameter binding provided by the driver/ORM.",
    "SSRF": "Validate and allow-list destination hosts/IPs before making outbound requests based on user input; "
            "block requests to internal/metadata IP ranges.",
    "INSECURE_FILE_PERMISSIONS": "Avoid world-writable permissions (777). Grant the minimum permissions required "
                                  "for the application to function.",
    "CSRF_MISSING": "Enable CSRF protection (tokens / SameSite cookies) on all state-changing endpoints; avoid "
                     "blanket csrf_exempt decorators.",
}

LANGUAGE_BY_EXTENSION = {
    ".py": "Python", ".java": "Java", ".js": "JavaScript", ".jsx": "JavaScript (JSX)",
    ".ts": "TypeScript", ".tsx": "TypeScript (TSX)", ".c": "C", ".cpp": "C++", ".cc": "C++",
    ".h": "C/C++ Header", ".hpp": "C++ Header", ".php": "PHP", ".go": "Go", ".rb": "Ruby",
    ".cs": "C#", ".swift": "Swift", ".kt": "Kotlin", ".rs": "Rust", ".sql": "SQL",
    ".html": "HTML", ".sh": "Shell", ".pl": "Perl", ".scala": "Scala", ".m": "Objective-C",
    ".dart": "Dart", ".txt": "Plain Text",
}


def guess_language(filename: str, code: str = "") -> str:
    import os
    ext = os.path.splitext(filename)[1].lower()
    if ext in LANGUAGE_BY_EXTENSION:
        return LANGUAGE_BY_EXTENSION[ext]
    # very light heuristic fallback based on content
    if "def " in code and ":" in code:
        return "Python"
    if "function " in code and "{" in code:
        return "JavaScript"
    if "#include" in code:
        return "C/C++"
    if "public class" in code:
        return "Java"
    return "Unknown"


def calculate_risk(severity: str, cwe: str, confidence: float = DEFAULT_CONFIDENCE) -> float:
    sev = SEVERITY_SCORE.get(severity.upper(), 5)
    expl = EXPLOITABILITY.get(cwe, 5)
    impact = IMPACT.get(cwe, 5)
    risk = 0.30 * sev + 0.30 * expl + 0.30 * impact + 0.10 * (confidence * 10)
    return round(risk, 2)


def risk_level(score: float) -> str:
    if score >= 8.5:
        return "CRITICAL"
    if score >= 7:
        return "HIGH"
    if score >= 4:
        return "MEDIUM"
    return "LOW"


def detect_rule_based_vulnerabilities(code: str, filename: str):
    """Line-based multi-language regex scan. Mirrors the notebook's
    `detect_rule_based_vulnerabilities` but with an expanded rule set."""
    findings = []
    lines = code.splitlines()
    for line_number, line in enumerate(lines, start=1):
        for rule in SECURITY_RULES:
            matched = False
            for pattern in rule["patterns"]:
                try:
                    if re.search(pattern, line, re.IGNORECASE):
                        matched = True
                        break
                except re.error:
                    continue
            if matched:
                score = calculate_risk(rule["severity"], rule["cwe"])
                findings.append({
                    "filename": filename,
                    "line_number": line_number,
                    "line": line.strip()[:400],
                    "vulnerability_id": rule["id"],
                    "vulnerability": rule["name"],
                    "cwe": rule["cwe"],
                    "severity": rule["severity"],
                    "detection_method": "Rule-Based SAST",
                    "risk_score": score,
                    "risk_level": risk_level(score),
                    "recommendation": RECOMMENDATIONS.get(rule["id"], "Review this line for security best practices."),
                })
    # de-duplicate identical (line, vulnerability) pairs
    seen = set()
    unique = []
    for f in findings:
        key = (f["line_number"], f["vulnerability_id"])
        if key not in seen:
            seen.add(key)
            unique.append(f)
    return unique


def summarize_findings(findings):
    severity_breakdown = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
    cwe_breakdown = {}
    total_score = 0.0
    for f in findings:
        severity_breakdown[f["risk_level"]] = severity_breakdown.get(f["risk_level"], 0) + 1
        cwe_breakdown[f["cwe"]] = cwe_breakdown.get(f["cwe"], 0) + 1
        total_score += f["risk_score"]
    overall_score = round(total_score / len(findings), 2) if findings else 0.0
    overall_level = risk_level(overall_score) if findings else "LOW"
    return {
        "severity_breakdown": severity_breakdown,
        "cwe_breakdown": cwe_breakdown,
        "overall_risk_score": overall_score,
        "overall_risk_level": overall_level,
    }


def get_context(code: str, line_number: int, window: int = 5) -> str:
    lines = code.splitlines()
    start = max(0, line_number - 1 - window)
    end = min(len(lines), line_number + window)
    return "\n".join(lines[start:end])
