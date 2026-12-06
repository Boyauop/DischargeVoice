from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Protocol

from app.models import DischargePlan


class AssistantProvider(Protocol):
    def answer(self, question: str, plan: DischargePlan, context: Dict[str, List[str]]) -> Optional[str]:
        ...


@dataclass
class RuleBasedAssistantProvider:
    """Deterministic provider that answers only from structured discharge-plan content."""

    def answer(self, question: str, plan: DischargePlan, context: Dict[str, List[str]]) -> Optional[str]:
        normalized = question.lower()

        if "med" in normalized or "medicine" in normalized:
            items = context.get("medications", [])
            if not items:
                return None
            return "Here are your medication instructions: " + " ".join(items)

        if "follow" in normalized or "appointment" in normalized:
            items = context.get("follow_up", [])
            if not items:
                return None
            return "Here are your follow-up appointments: " + " ".join(items)

        if "warning" in normalized or "danger" in normalized or "symptom" in normalized:
            items = context.get("warning_signs", [])
            if not items:
                return None
            return "Watch for these warning signs: " + " ".join(items)

        if "home" in normalized or "diet" in normalized or "activity" in normalized or "wound" in normalized:
            items = context.get("home_care", [])
            if not items:
                return None
            return "Here are your home-care instructions: " + " ".join(items)

        if "summary" in normalized and plan.discharge_summary:
            return f"Your discharge summary says: {plan.discharge_summary}"

        return None
