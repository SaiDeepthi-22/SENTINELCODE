from datetime import datetime
from typing import List, Optional, Any, Dict

from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ---------------------------------------------------------------- Auth ----
class SignupRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    full_name: Optional[str] = ""


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    username: str
    user_id: Optional[int] = None


class UserOut(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str] = ""
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ------------------------------------------------------------ Analysis ----
class AnalyzeRequest(BaseModel):
    filename: str = "snippet.txt"
    language: Optional[str] = None
    code: str
    use_ai: bool = True


class Finding(BaseModel):
    filename: str
    line_number: int
    line: str
    vulnerability_id: str
    vulnerability: str
    cwe: str
    severity: str
    detection_method: str
    risk_score: float
    risk_level: str
    recommendation: str
    secure_example: Optional[str] = None
    ai_explanation: Optional[str] = None
    ai_attack_scenario: Optional[str] = None


class AnalyzeResponse(BaseModel):
    filename: str
    language: str
    lines_of_code: int
    total_findings: int
    overall_risk_score: float
    overall_risk_level: str
    severity_breakdown: Dict[str, int]
    cwe_breakdown: Dict[str, int]
    findings: List[Finding]
    ai_enriched: bool
    history_id: Optional[int] = None


class HistoryItemOut(BaseModel):
    id: int
    filename: str
    language: str
    total_findings: int
    overall_risk_score: float
    overall_risk_level: str
    ai_enriched: bool
    created_at: datetime
    username: Optional[str] = None

    class Config:
        from_attributes = True


class HistoryDetailOut(HistoryItemOut):
    findings: List[Finding]
    summary: Dict[str, Any]
    code_snippet: Optional[str] = None


# -------------------------------------------------------------- Admin ----
class ApiConfigIn(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    provider: str = Field(pattern="^(none|gemini|openai)$")
    api_key: str = ""
    model_name: str = ""
    is_enabled: bool = False


class ApiConfigOut(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    provider: str
    api_key_masked: str
    model_name: str
    is_enabled: bool
    updated_at: Optional[datetime] = None


class AdminStats(BaseModel):
    total_users: int
    active_users: int
    total_analyses: int
    total_findings: int
    critical_findings: int
    high_findings: int


# ------------------------------------------------------------ Chatbot ----
class ChatRequest(BaseModel):
    message: str
    context: Optional[str] = None  # e.g. current analysis findings as text


class ChatResponse(BaseModel):
    reply: str
    source: str  # "ai" | "knowledge_base"
