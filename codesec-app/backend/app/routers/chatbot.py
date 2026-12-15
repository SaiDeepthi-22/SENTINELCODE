from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..deps import get_current_principal, CurrentPrincipal
from ..chatbot import get_reply

router = APIRouter(prefix="/api/chatbot", tags=["chatbot"])


@router.post("", response_model=schemas.ChatResponse)
def chat(
    payload: schemas.ChatRequest,
    db: Session = Depends(get_db),
    principal: CurrentPrincipal = Depends(get_current_principal),
):
    reply, source = get_reply(db, payload.message, payload.context)

    user_id = principal.user_id if principal.role == "user" else None
    db.add(models.ChatMessage(user_id=user_id, role="user", content=payload.message))
    db.add(models.ChatMessage(user_id=user_id, role="assistant", content=reply))
    db.commit()

    return schemas.ChatResponse(reply=reply, source=source)
