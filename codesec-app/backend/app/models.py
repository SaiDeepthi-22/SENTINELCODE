from datetime import datetime

from sqlalchemy import (
    Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Float
)
from sqlalchemy.orm import relationship

from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(80), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(120), default="")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    analyses = relationship(
        "AnalysisHistory", back_populates="owner", cascade="all, delete-orphan"
    )
    chats = relationship(
        "ChatMessage", back_populates="owner", cascade="all, delete-orphan"
    )


class AnalysisHistory(Base):
    __tablename__ = "analysis_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    filename = Column(String(255), nullable=False)
    language = Column(String(50), default="unknown")
    lines_of_code = Column(Integer, default=0)

    code_snippet = Column(Text)  # truncated original code for reference
    findings_json = Column(Text)  # JSON-encoded list of findings
    summary_json = Column(Text)  # JSON-encoded severity/CWE summary

    total_findings = Column(Integer, default=0)
    overall_risk_score = Column(Float, default=0.0)
    overall_risk_level = Column(String(20), default="LOW")

    ai_enriched = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="analyses")


class ApiConfig(Base):
    """Singleton-style table (one active row) holding the AI provider
    configuration managed by the Admin from the 'API Integration' screen."""
    __tablename__ = "api_config"

    id = Column(Integer, primary_key=True, index=True)
    provider = Column(String(30), default="none")   # none | gemini | openai
    api_key = Column(String(255), default="")
    model_name = Column(String(120), default="")
    is_enabled = Column(Boolean, default=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    role = Column(String(10))  # user | assistant
    content = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="chats")
