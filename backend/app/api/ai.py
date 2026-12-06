from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.ai import AIRequest, AIResponse
from app.services.ai.base import AIProvider
from app.services.ai.ollama import OllamaUnavailable
from app.services.ai.context import get_user_context
from app.services.ai.factory import get_ai_provider


router = APIRouter(prefix="/ai", tags=["ai"])


@router.post(
    "/insights",
    response_model=AIResponse,
    summary="Generate an ai insight",
    description=(
        "Generates an insight from the current user's sessions, goals, and stats"
        " for the requested period. An optional focus narrows the provider's analysis."
    ),
)
async def create_insight(
    payload: AIRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    provider: AIProvider = Depends(get_ai_provider),
) -> AIResponse:
    context = get_user_context(
        db=db,
        user_id=current_user.id,
        period=payload.period,
    )
    if payload.focus is not None:
        context["focus"] = payload.focus

    try:
        return await provider.generate_insight(context)
    except (OllamaUnavailable) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
