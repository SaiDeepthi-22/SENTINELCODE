import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..deps import require_admin

router = APIRouter(prefix="/api/admin", tags=["admin"])


def _mask(key: str) -> str:
    if not key:
        return ""
    if len(key) <= 8:
        return "*" * len(key)
    return key[:4] + "*" * (len(key) - 8) + key[-4:]


# --------------------------------------------------------- API Integration
@router.get("/config", response_model=schemas.ApiConfigOut)
def get_config(db: Session = Depends(get_db), _=Depends(require_admin)):
    cfg = db.query(models.ApiConfig).first()
    if not cfg:
        return schemas.ApiConfigOut(provider="none", api_key_masked="", model_name="", is_enabled=False)
    return schemas.ApiConfigOut(
        provider=cfg.provider, api_key_masked=_mask(cfg.api_key),
        model_name=cfg.model_name, is_enabled=cfg.is_enabled, updated_at=cfg.updated_at,
    )


@router.post("/config", response_model=schemas.ApiConfigOut)
def set_config(payload: schemas.ApiConfigIn, db: Session = Depends(get_db), _=Depends(require_admin)):
    cfg = db.query(models.ApiConfig).first()
    if not cfg:
        cfg = models.ApiConfig()
        db.add(cfg)
    cfg.provider = payload.provider
    if payload.api_key:  # only overwrite key if a new one is provided
        cfg.api_key = payload.api_key
    cfg.model_name = payload.model_name
    cfg.is_enabled = payload.is_enabled
    db.commit()
    db.refresh(cfg)
    return schemas.ApiConfigOut(
        provider=cfg.provider, api_key_masked=_mask(cfg.api_key),
        model_name=cfg.model_name, is_enabled=cfg.is_enabled, updated_at=cfg.updated_at,
    )


# ------------------------------------------------------------------ History
@router.get("/history", response_model=List[schemas.HistoryItemOut])
def all_history(
    db: Session = Depends(get_db),
    _=Depends(require_admin),
    username: Optional[str] = None,
    risk_level: Optional[str] = None,
):
    q = db.query(models.AnalysisHistory, models.User.username).join(
        models.User, models.AnalysisHistory.user_id == models.User.id
    )
    if username:
        q = q.filter(models.User.username.ilike(f"%{username}%"))
    if risk_level:
        q = q.filter(models.AnalysisHistory.overall_risk_level == risk_level.upper())
    rows = q.order_by(models.AnalysisHistory.created_at.desc()).all()

    out = []
    for history, uname in rows:
        item = schemas.HistoryItemOut.model_validate(history)
        item.username = uname
        out.append(item)
    return out


@router.get("/history/{history_id}", response_model=schemas.HistoryDetailOut)
def admin_history_detail(history_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    row = db.query(models.AnalysisHistory).filter(models.AnalysisHistory.id == history_id).first()
    if not row:
        raise HTTPException(404, "History record not found.")
    user = db.query(models.User).filter(models.User.id == row.user_id).first()
    summary = json.loads(row.summary_json or "{}")
    findings = json.loads(row.findings_json or "[]")
    return schemas.HistoryDetailOut(
        id=row.id, filename=row.filename, language=row.language,
        total_findings=row.total_findings, overall_risk_score=row.overall_risk_score,
        overall_risk_level=row.overall_risk_level, ai_enriched=row.ai_enriched,
        created_at=row.created_at, findings=findings, summary=summary,
        code_snippet=row.code_snippet, username=user.username if user else None,
    )


# -------------------------------------------------------------- Users -----
@router.get("/users", response_model=List[schemas.UserOut])
def list_users(db: Session = Depends(get_db), _=Depends(require_admin)):
    return db.query(models.User).order_by(models.User.created_at.desc()).all()


@router.patch("/users/{user_id}/toggle-active", response_model=schemas.UserOut)
def toggle_user_active(user_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found.")
    user.is_active = not user.is_active
    db.commit()
    db.refresh(user)
    return user


@router.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(404, "User not found.")
    db.delete(user)
    db.commit()
    return {"detail": "User deleted."}


# -------------------------------------------------------------- Stats -----
@router.get("/stats", response_model=schemas.AdminStats)
def stats(db: Session = Depends(get_db), _=Depends(require_admin)):
    total_users = db.query(models.User).count()
    active_users = db.query(models.User).filter(models.User.is_active == True).count()  # noqa: E712
    histories = db.query(models.AnalysisHistory).all()
    total_analyses = len(histories)
    total_findings = sum(h.total_findings for h in histories)
    critical = sum(1 for h in histories if h.overall_risk_level == "CRITICAL")
    high = sum(1 for h in histories if h.overall_risk_level == "HIGH")
    return schemas.AdminStats(
        total_users=total_users, active_users=active_users,
        total_analyses=total_analyses, total_findings=total_findings,
        critical_findings=critical, high_findings=high,
    )
