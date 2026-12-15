import json

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..deps import get_current_user
from ..analyzer import run_analysis
from ..config import MAX_FILE_SIZE, MAX_CODE_CHARS

router = APIRouter(prefix="/api/analyze", tags=["analysis"])


def _persist_and_respond(db: Session, user: models.User, result: dict, code: str) -> schemas.AnalyzeResponse:
    history = models.AnalysisHistory(
        user_id=user.id,
        filename=result["filename"],
        language=result["language"],
        lines_of_code=result["lines_of_code"],
        code_snippet=code[:20000],
        findings_json=json.dumps(result["findings"]),
        summary_json=json.dumps({
            "severity_breakdown": result["severity_breakdown"],
            "cwe_breakdown": result["cwe_breakdown"],
        }),
        total_findings=result["total_findings"],
        overall_risk_score=result["overall_risk_score"],
        overall_risk_level=result["overall_risk_level"],
        ai_enriched=result["ai_enriched"],
    )
    db.add(history)
    db.commit()
    db.refresh(history)

    return schemas.AnalyzeResponse(**result, history_id=history.id)


@router.post("", response_model=schemas.AnalyzeResponse)
def analyze_code(
    payload: schemas.AnalyzeRequest,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    if len(payload.code) > MAX_CODE_CHARS:
        raise HTTPException(400, f"Code exceeds max size of {MAX_CODE_CHARS} characters.")
    if not payload.code.strip():
        raise HTTPException(400, "No code provided.")

    result = run_analysis(
        db, filename=payload.filename, code=payload.code,
        language=payload.language, use_ai=payload.use_ai,
    )
    return _persist_and_respond(db, user, result, payload.code)


@router.post("/file", response_model=schemas.AnalyzeResponse)
async def analyze_file(
    file: UploadFile = File(...),
    use_ai: bool = Form(True),
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    raw = await file.read()
    if len(raw) > MAX_FILE_SIZE:
        raise HTTPException(400, "File too large (max 1MB).")
    try:
        code = raw.decode("utf-8", errors="replace")
    except Exception:
        raise HTTPException(400, "Could not decode file as text.")

    if not code.strip():
        raise HTTPException(400, "Uploaded file is empty.")

    result = run_analysis(db, filename=file.filename, code=code, language=None, use_ai=use_ai)
    return _persist_and_respond(db, user, result, code)
