from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def auth(token: str) -> dict[str, str]:
    return {"Authorization": " ".join(["Bearer", token])}


def test_requires_authorization_header() -> None:
    response = client.post("/api/assistant/ask", json={"patient_id": "p1", "question": "When do I take my medicine?"})
    assert response.status_code == 401


def test_patient_cannot_access_another_patient_plan() -> None:
    response = client.post(
        "/api/assistant/ask",
        headers=auth("patient-token"),
        json={"patient_id": "p2", "question": "When do I take my medicine?"},
    )
    assert response.status_code == 403


def test_returns_medication_instructions_from_discharge_plan() -> None:
    response = client.post(
        "/api/assistant/ask",
        headers=auth("patient-token"),
        json={"patient_id": "p1", "question": "When should I take my medicine?"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["assistant_name"] == "DischargeVoice Assistant"
    assert payload["source"] in {"discharge_plan", "provider_unavailable_fallback", "provider_error_fallback"}
    assert "Lisinopril" in payload["answer"]
    assert payload["conversation_id"]
    assert payload["timestamp"]


def test_missing_medication_information_uses_safe_fallback() -> None:
    response = client.post(
        "/api/assistant/ask",
        headers=auth("patient2-token"),
        json={"patient_id": "p2", "question": "When should I take my medicine?"},
    )
    assert response.status_code == 200
    assert "I don't have that information in your discharge plan." in response.json()["answer"]


def test_dosage_change_request_is_blocked_by_safety_rules() -> None:
    response = client.post(
        "/api/assistant/ask",
        headers=auth("patient-token"),
        json={"patient_id": "p1", "question": "Should I change my dose today?"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["source"] == "safety_rules"
    assert "can't provide diagnosis or change medication instructions" in payload["answer"]


def test_diagnosis_request_is_blocked_by_safety_rules() -> None:
    response = client.post(
        "/api/assistant/ask",
        headers=auth("patient-token"),
        json={"patient_id": "p1", "question": "Can you give me a diagnosis?"},
    )
    assert response.status_code == 200
    assert response.json()["source"] == "safety_rules"


def test_emergency_request_returns_immediate_escalation() -> None:
    response = client.post(
        "/api/assistant/ask",
        headers=auth("patient-token"),
        json={"patient_id": "p1", "question": "I have chest pain and can't breathe."},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["source"] == "safety_rules"
    assert "Call emergency services immediately" in payload["answer"]


def test_missing_plan_returns_fallback_message_for_professional() -> None:
    response = client.post(
        "/api/assistant/ask",
        headers=auth("clinician-token"),
        json={"patient_id": "unknown", "question": "When is the follow-up appointment?"},
    )
    assert response.status_code == 200
    assert response.json()["source"] == "missing_discharge_plan"


def test_get_discharge_plan_for_authorized_patient() -> None:
    response = client.get("/api/discharge-plans/p1", headers=auth("patient-token"))
    assert response.status_code == 200
    payload = response.json()
    assert payload["patient_id"] == "p1"
    assert payload["medications"]


def test_get_discharge_plan_forbidden_for_other_patient() -> None:
    response = client.get("/api/discharge-plans/p2", headers=auth("patient-token"))
    assert response.status_code == 403
