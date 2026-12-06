from __future__ import annotations

from typing import Dict, Optional, Protocol

from app.models import DischargePlan


class DischargePlanRepository(Protocol):
    def get_for_patient(self, patient_id: str) -> Optional[DischargePlan]:
        ...


class InMemoryDischargePlanRepository:
    """Development repository for local/testing use until database integration is configured."""

    def __init__(self, plans: Optional[Dict[str, DischargePlan]] = None) -> None:
        self._plans = plans or {}

    def get_for_patient(self, patient_id: str) -> Optional[DischargePlan]:
        return self._plans.get(patient_id)
