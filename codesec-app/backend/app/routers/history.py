import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..deps import get_current_user

router = APIRouter(prefix="/api/history", tags=["history"])


@router.get("", response_model=List[schemas.HistoryItemOut])
def list_history(db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    rows = (
        db.query(models.AnalysisHistory)
        .filter(models.AnalysisHistory.user_id == user.id)
        .order_by(models.AnalysisHistory.created_at.desc())
        .all()
    )
    return rows


@router.get("/{history_id}", response_model=schemas.HistoryDetailOut)
def get_history_detail(history_id: int, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    row = (
        db.query(models.AnalysisHistory)
        .filter(models.AnalysisHistory.id == history_id, models.AnalysisHistory.user_id == user.id)
        .first()
    )
    if not row:
        raise HTTPException(404, "History record not found.")
    summary = json.loads(row.summary_json or "{}")
    findings = json.loads(row.findings_json or "[]")
    return schemas.HistoryDetailOut(
        id=row.id, filename=row.filename, language=row.language,
        total_findings=row.total_findings, overall_risk_score=row.overall_risk_score,
        overall_risk_level=row.overall_risk_level, ai_enriched=row.ai_enriched,
        created_at=row.created_at, findings=findings, summary=summary,
        code_snippet=row.code_snippet,
    )


@router.delete("/{history_id}")
def delete_history(history_id: int, db: Session = Depends(get_db), user: models.User = Depends(get_current_user)):
    row = (
        db.query(models.AnalysisHistory)
        .filter(models.AnalysisHistory.id == history_id, models.AnalysisHistory.user_id == user.id)
        .first()
    )
    if not row:
        raise HTTPException(404, "History record not found.")
    db.delete(row)
    db.commit()
    return {"detail": "Deleted."}
