from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

from app.ai.provider import AssistantProvider, RuleBasedAssistantProvider
from app.ai.safety import MISSING_INFORMATION_MESSAGE, SafetyValidator
from app.models import DischargePlan
from app.repositories.discharge_repository import DischargePlanRepository


@dataclass(frozen=True)
class AssistantResponse:
    assistant_name: str
    answer: str
    source: str


class AssistantService:
    def __init__(
        self,
        repository: DischargePlanRepository,
        provider: AssistantProvider | None = None,
        safety_validator: SafetyValidator | None = None,
    ) -> None:
        self._repository = repository
        self._provider = provider or RuleBasedAssistantProvider()
        self._safety = safety_validator or SafetyValidator()

    def ask(self, patient_id: str, question: str) -> AssistantResponse:
        safety_decision = self._safety.evaluate(question)
        if safety_decision.blocked:
            return AssistantResponse(
                assistant_name="DischargeVoice Assistant",
                answer=safety_decision.response or MISSING_INFORMATION_MESSAGE,
                source="safety_rules",
            )

        plan = self._repository.get_for_patient(patient_id)
        if not plan:
            return AssistantResponse(
                assistant_name="DischargeVoice Assistant",
                answer=MISSING_INFORMATION_MESSAGE,
                source="missing_discharge_plan",
            )

        context = self._build_limited_context(question, plan)
        answer = self._provider.answer(question=question, plan=plan, context=context)
        if not answer:
            return AssistantResponse(
                assistant_name="DischargeVoice Assistant",
                answer=MISSING_INFORMATION_MESSAGE,
                source="missing_context",
            )

        return AssistantResponse(
            assistant_name="DischargeVoice Assistant",
            answer=answer,
            source="discharge_plan",
        )

    def _build_limited_context(self, question: str, plan: DischargePlan) -> Dict[str, List[str]]:
        normalized = question.lower()
        context: Dict[str, List[str]] = {}

        if "med" in normalized or "medicine" in normalized:
            context["medications"] = [
                self._format_medication(medication) for medication in plan.medications
            ]

        if "follow" in normalized or "appointment" in normalized:
            context["follow_up"] = [
                self._format_follow_up(appointment)
                for appointment in plan.follow_up_appointments
            ]

        if "warning" in normalized or "danger" in normalized or "symptom" in normalized:
            context["warning_signs"] = [
                f"{item.symptom}: {item.action}" for item in plan.warning_signs
            ]

        if "home" in normalized or "diet" in normalized or "activity" in normalized or "wound" in normalized:
            context["home_care"] = [
                f"{item.category}: {item.instruction}" for item in plan.home_care_instructions
            ]

        return context

    @staticmethod
    def _format_medication(medication) -> str:
        details = [medication.name]
        if medication.dose:
            details.append(medication.dose)
        if medication.frequency:
            details.append(medication.frequency)
        if medication.timing:
            details.append(medication.timing)
        if medication.instructions:
            details.append(medication.instructions)
        return " - ".join(details)

    @staticmethod
    def _format_follow_up(appointment) -> str:
        details = [appointment.provider]
        if appointment.date:
            details.append(str(appointment.date))
        if appointment.time:
            details.append(appointment.time)
        if appointment.purpose:
            details.append(appointment.purpose)
        return " - ".join(details)
