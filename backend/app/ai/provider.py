from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Protocol

import httpx

from app.models import DischargePlan


class AIProviderUnavailable(Exception):
    pass


class AIProviderError(Exception):
    pass


class AssistantProvider(Protocol):
    name: str

    def answer(self, question: str, plan: DischargePlan, context: Dict[str, List[str]]) -> Optional[str]:
        ...


@dataclass
class RuleBasedAssistantProvider:
    name: str = "rule_based"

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


@dataclass
class OpenAIChatProvider:
    api_key: str
    model: str
    base_url: str
    timeout_seconds: float
    name: str = "openai"

    def answer(self, question: str, plan: DischargePlan, context: Dict[str, List[str]]) -> Optional[str]:
        if not self.api_key:
            raise AIProviderUnavailable("AI provider is not configured.")

        system_prompt = (
            "You are DischargeVoice Assistant, a healthcare discharge education assistant. "
            "Use only authorized discharge-plan information in CONTEXT as primary source. "
            "Never invent patient data, medications, doses, appointments, warning signs, labs, or clinician approvals. "
            "Never diagnose or prescribe, and never tell patients to stop or change medication. "
            "If information is missing, clearly say it is unavailable in discharge plan and advise contacting healthcare professional or pharmacist. "
            "If emergency risk is suggested, advise immediate emergency care. "
            "Separate clinician-provided instructions from general education. Use simple language."
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": (
                    f"PATIENT_ID: {plan.patient_id}\n"
                    f"QUESTION: {question}\n"
                    f"CONTEXT: {context}"
                ),
            },
        ]

        try:
            with httpx.Client(timeout=self.timeout_seconds) as client:
                response = client.post(
                    f"{self.base_url.rstrip('/')}/chat/completions",
                    headers={
                        "Authorization": " ".join(["Bearer", self.api_key]),
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": self.model,
                        "messages": messages,
                        "temperature": 0.1,
                    },
                )
        except httpx.TimeoutException as exc:
            raise AIProviderError("AI provider request timed out.") from exc
        except httpx.HTTPError as exc:
            raise AIProviderError("AI provider request failed.") from exc

        if response.status_code == 429:
            raise AIProviderError("AI provider rate limit reached.")

        if response.status_code >= 400:
            raise AIProviderError("AI provider returned an error.")

        payload = response.json()
        choices = payload.get("choices", [])
        if not choices:
            raise AIProviderError("AI provider returned no choices.")

        message = choices[0].get("message", {})
        content = (message.get("content") or "").strip()
        if not content:
            raise AIProviderError("AI provider returned empty content.")

        return content
