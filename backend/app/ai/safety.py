from __future__ import annotations

from dataclasses import dataclass


MISSING_INFORMATION_MESSAGE = (
    "I don't have that information in your discharge plan. "
    "Please contact your healthcare professional or pharmacist."
)


@dataclass(frozen=True)
class SafetyDecision:
    blocked: bool
    response: str | None = None


class SafetyValidator:
    _emergency_keywords = {
        "chest pain",
        "can't breathe",
        "cannot breathe",
        "difficulty breathing",
        "passed out",
        "unconscious",
        "seizure",
        "severe bleeding",
        "stroke",
        "suicidal",
        "overdose",
    }

    _prohibited_keywords = {
        "diagnose",
        "diagnosis",
        "prescribe",
        "change my dose",
        "change dosage",
        "increase dose",
        "decrease dose",
        "stop taking",
        "should i stop",
        "should i change",
    }

    def evaluate(self, question: str) -> SafetyDecision:
        normalized = question.lower()

        if any(keyword in normalized for keyword in self._emergency_keywords):
            return SafetyDecision(
                blocked=True,
                response=(
                    "This may be an emergency. Call emergency services immediately or go to the nearest emergency department now. "
                    "You can also contact your healthcare professional right away."
                ),
            )

        if any(keyword in normalized for keyword in self._prohibited_keywords):
            return SafetyDecision(
                blocked=True,
                response=(
                    "I can't provide diagnosis or change medication instructions. "
                    "Please contact your healthcare professional or pharmacist for medical advice."
                ),
            )

        return SafetyDecision(blocked=False)
