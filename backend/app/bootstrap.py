from __future__ import annotations

from datetime import date

from app.models import (
    DischargePlan,
    FollowUpAppointment,
    HomeCareInstruction,
    Medication,
    WarningSign,
)
from app.repositories.discharge_repository import InMemoryDischargePlanRepository


def build_repository() -> InMemoryDischargePlanRepository:
    plans = {
        "p1": DischargePlan(
            patient_id="p1",
            patient_name="Jane Doe",
            discharge_date=date(2026, 12, 1),
            facility="General Hospital",
            responsible_professional="Dr. Smith",
            clinical_condition="Post-operative recovery",
            discharge_summary="Recovering well after procedure, monitor symptoms and follow medication plan.",
            medications=[
                Medication(
                    name="Lisinopril",
                    dose="10 mg",
                    frequency="once daily",
                    timing="morning",
                    instructions="Take with water.",
                )
            ],
            follow_up_appointments=[
                FollowUpAppointment(
                    provider="Cardiology Clinic",
                    facility="General Hospital",
                    date=date(2026, 12, 10),
                    time="10:00",
                    purpose="Post-discharge review",
                )
            ],
            warning_signs=[
                WarningSign(
                    symptom="Chest pain",
                    action="Call emergency services immediately.",
                    urgency="high",
                )
            ],
            home_care_instructions=[
                HomeCareInstruction(
                    category="Activity",
                    instruction="Walk for 10 minutes twice daily unless advised otherwise.",
                )
            ],
        ),
        "p2": DischargePlan(
            patient_id="p2",
            patient_name="John Roe",
            discharge_summary="Follow your care team instructions.",
        ),
    }
    return InMemoryDischargePlanRepository(plans=plans)
