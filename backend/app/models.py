from __future__ import annotations

from datetime import date as DateValue
from typing import List, Optional

from pydantic import BaseModel, Field


class Medication(BaseModel):
    name: str
    strength: Optional[str] = None
    dose: Optional[str] = None
    route: Optional[str] = None
    frequency: Optional[str] = None
    timing: Optional[str] = None
    duration: Optional[str] = None
    instructions: Optional[str] = None


class FollowUpAppointment(BaseModel):
    provider: str
    facility: Optional[str] = None
    date: Optional[DateValue] = None
    time: Optional[str] = None
    purpose: Optional[str] = None


class WarningSign(BaseModel):
    symptom: str
    action: str
    urgency: Optional[str] = None


class HomeCareInstruction(BaseModel):
    category: str
    instruction: str


class DischargePlan(BaseModel):
    patient_id: str
    patient_name: str
    discharge_date: Optional[DateValue] = None
    facility: Optional[str] = None
    responsible_professional: Optional[str] = None
    clinical_condition: Optional[str] = None
    discharge_summary: Optional[str] = None
    medications: List[Medication] = Field(default_factory=list)
    follow_up_appointments: List[FollowUpAppointment] = Field(default_factory=list)
    warning_signs: List[WarningSign] = Field(default_factory=list)
    home_care_instructions: List[HomeCareInstruction] = Field(default_factory=list)
