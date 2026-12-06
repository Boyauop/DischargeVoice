from __future__ import annotations

from fastapi import Depends, FastAPI

from app.auth import UserContext, authorize_patient_access
from app.bootstrap import build_repository
from app.schemas import AssistantAskRequest, AssistantAskResponse
from app.services.assistant_service import AssistantService

app = FastAPI(title="DischargeVoice Backend", version="0.1.0")

assistant_service = AssistantService(repository=build_repository())


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/assistant/ask", response_model=AssistantAskResponse)
def ask_assistant(
    payload: AssistantAskRequest,
    _: UserContext = Depends(lambda: authorize_patient_access(payload.patient_id)),
) -> AssistantAskResponse:
    response = assistant_service.ask(patient_id=payload.patient_id, question=payload.question)
    return AssistantAskResponse(
        assistant_name=response.assistant_name,
        answer=response.answer,
        source=response.source,
    )
