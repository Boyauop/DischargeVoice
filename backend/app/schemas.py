from __future__ import annotations

from datetime import date as DateValue

from pydantic import BaseModel, Field


class AssistantAskRequest(BaseModel):
    patient_id: str = Field(min_length=1)
    question: str = Field(min_length=1, max_length=1000)
    conversation_id: str | None = Field(default=None, max_length=100)


class AssistantAskResponse(BaseModel):
    assistant_name: str
    answer: str
    source: str
    provider: str
    provider_warning: str | None = None
    conversation_id: str
    timestamp: str


class MedicationResponse(BaseModel):
    name: str
    strength: str | None = None
    dose: str | None = None
    route: str | None = None
    frequency: str | None = None
    timing: str | None = None
    duration: str | None = None
    instructions: str | None = None


class FollowUpAppointmentResponse(BaseModel):
    provider: str
    facility: str | None = None
    date: DateValue | None = None
    time: str | None = None
    purpose: str | None = None


class WarningSignResponse(BaseModel):
    symptom: str
    action: str
    urgency: str | None = None


class HomeCareInstructionResponse(BaseModel):
    category: str
    instruction: str


class DischargePlanResponse(BaseModel):
    patient_id: str
    patient_name: str
    discharge_date: DateValue | None = None
    facility: str | None = None
    responsible_professional: str | None = None
    clinical_condition: str | None = None
    discharge_summary: str | None = None
    medications: list[MedicationResponse]
    follow_up_appointments: list[FollowUpAppointmentResponse]
    warning_signs: list[WarningSignResponse]
    home_care_instructions: list[HomeCareInstructionResponse]
