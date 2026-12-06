from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException, status

from app.auth import UserContext, require_user
from app.bootstrap import build_repository
from app.schemas import AssistantAskRequest, AssistantAskResponse, DischargePlanResponse
from app.services.assistant_service import AssistantService

app = FastAPI(title="DischargeVoice Backend", version="0.2.0")

assistant_service = AssistantService(repository=build_repository())


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


def authorize_patient_access(payload_patient_id: str, user: UserContext) -> UserContext:
    if user.role == "patient" and user.patient_id != payload_patient_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Patients can only access their own discharge plan.",
        )
    return user


@app.post("/api/assistant/ask", response_model=AssistantAskResponse)
def ask_assistant(
    payload: AssistantAskRequest,
    user: UserContext = Depends(require_user),
) -> AssistantAskResponse:
    authorize_patient_access(payload.patient_id, user)
    response = assistant_service.ask(
        patient_id=payload.patient_id,
        question=payload.question,
        conversation_id=payload.conversation_id,
    )
    return AssistantAskResponse(
        assistant_name=response.assistant_name,
        answer=response.answer,
        source=response.source,
        provider=response.provider,
        provider_warning=response.provider_warning,
        conversation_id=response.conversation_id,
        timestamp=response.timestamp,
    )


@app.get("/api/discharge-plans/{patient_id}", response_model=DischargePlanResponse)
def get_discharge_plan(
    patient_id: str,
    user: UserContext = Depends(require_user),
) -> DischargePlanResponse:
    authorize_patient_access(patient_id, user)
    plan = assistant_service.get_discharge_plan(patient_id)
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Discharge plan not found.")
    return DischargePlanResponse(**plan.model_dump())
