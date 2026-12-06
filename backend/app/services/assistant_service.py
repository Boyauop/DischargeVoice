from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Dict, List
from uuid import uuid4

from app.ai.provider import (
    AIProviderError,
    AIProviderUnavailable,
    AssistantProvider,
    OpenAIChatProvider,
    RuleBasedAssistantProvider,
)
from app.ai.safety import MISSING_INFORMATION_MESSAGE, SafetyValidator
from app.config import get_settings
from app.models import DischargePlan
from app.repositories.discharge_repository import DischargePlanRepository


@dataclass(frozen=True)
class AssistantResponse:
    assistant_name: str
    answer: str
    source: str
    provider: str
    provider_warning: str | None
    conversation_id: str
    timestamp: str


class AssistantService:
    def __init__(
        self,
        repository: DischargePlanRepository,
        provider: AssistantProvider | None = None,
        safety_validator: SafetyValidator | None = None,
    ) -> None:
        self._repository = repository
        self._provider = provider or self._build_provider_from_settings()
        self._safety = safety_validator or SafetyValidator()

    def ask(self, patient_id: str, question: str, conversation_id: str | None = None) -> AssistantResponse:
        active_conversation_id = conversation_id or str(uuid4())

        safety_decision = self._safety.evaluate(question)
        if safety_decision.blocked:
            return self._response(
                answer=safety_decision.response or MISSING_INFORMATION_MESSAGE,
                source="safety_rules",
                provider=self._provider.name,
                conversation_id=active_conversation_id,
            )

        plan = self._repository.get_for_patient(patient_id)
        if not plan:
            return self._response(
                answer=MISSING_INFORMATION_MESSAGE,
                source="missing_discharge_plan",
                provider=self._provider.name,
                conversation_id=active_conversation_id,
            )

        context = self._build_limited_context(question, plan)

        try:
            answer = self._provider.answer(question=question, plan=plan, context=context)
            if not answer:
                return self._response(
                    answer=MISSING_INFORMATION_MESSAGE,
                    source="missing_context",
                    provider=self._provider.name,
                    conversation_id=active_conversation_id,
                )
            return self._response(
                answer=answer,
                source="discharge_plan",
                provider=self._provider.name,
                conversation_id=active_conversation_id,
            )
        except AIProviderUnavailable:
            fallback_answer = RuleBasedAssistantProvider().answer(question, plan, context)
            if fallback_answer:
                return self._response(
                    answer=f"AI service is unavailable right now. {fallback_answer}",
                    source="provider_unavailable_fallback",
                    provider="rule_based",
                    provider_warning="AI provider is not configured.",
                    conversation_id=active_conversation_id,
                )
            return self._response(
                answer=(
                    "AI service is unavailable right now and I don't have that information "
                    "in your discharge plan. Please contact your healthcare professional or pharmacist."
                ),
                source="provider_unavailable_fallback",
                provider="rule_based",
                provider_warning="AI provider is not configured.",
                conversation_id=active_conversation_id,
            )
        except AIProviderError:
            fallback_answer = RuleBasedAssistantProvider().answer(question, plan, context)
            if fallback_answer:
                return self._response(
                    answer=f"I'm having trouble reaching the AI service. {fallback_answer}",
                    source="provider_error_fallback",
                    provider="rule_based",
                    provider_warning="AI provider request failed.",
                    conversation_id=active_conversation_id,
                )
            return self._response(
                answer=MISSING_INFORMATION_MESSAGE,
                source="provider_error_fallback",
                provider="rule_based",
                provider_warning="AI provider request failed.",
                conversation_id=active_conversation_id,
            )

    def get_discharge_plan(self, patient_id: str) -> DischargePlan | None:
        return self._repository.get_for_patient(patient_id)

    def _build_provider_from_settings(self) -> AssistantProvider:
        settings = get_settings()
        mode = settings.assistant_provider_mode

        if mode == "rule_based":
            return RuleBasedAssistantProvider()

        if mode == "external":
            return OpenAIChatProvider(
                api_key=settings.openai_api_key or "",
                model=settings.openai_model,
                base_url=settings.openai_base_url,
                timeout_seconds=settings.ai_timeout_seconds,
            )

        if settings.openai_api_key:
            return OpenAIChatProvider(
                api_key=settings.openai_api_key,
                model=settings.openai_model,
                base_url=settings.openai_base_url,
                timeout_seconds=settings.ai_timeout_seconds,
            )

        return RuleBasedAssistantProvider()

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

        if "summary" in normalized and plan.discharge_summary:
            context["discharge_summary"] = [plan.discharge_summary]

        return context

    def _response(
        self,
        *,
        answer: str,
        source: str,
        provider: str,
        conversation_id: str,
        provider_warning: str | None = None,
    ) -> AssistantResponse:
        return AssistantResponse(
            assistant_name="DischargeVoice Assistant",
            answer=answer,
            source=source,
            provider=provider,
            provider_warning=provider_warning,
            conversation_id=conversation_id,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )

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
