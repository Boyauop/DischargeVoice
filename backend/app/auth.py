from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

from fastapi import Depends, Header, HTTPException, status


@dataclass(frozen=True)
class UserContext:
    user_id: str
    role: str
    patient_id: Optional[str] = None


# Development-only token store for local testing.
TOKEN_STORE: Dict[str, UserContext] = {
    "patient-token": UserContext(user_id="patient-1", role="patient", patient_id="p1"),
    "patient2-token": UserContext(user_id="patient-2", role="patient", patient_id="p2"),
    "clinician-token": UserContext(user_id="clinician-1", role="professional"),
    "admin-token": UserContext(user_id="admin-1", role="admin"),
}


def require_user(authorization: str = Header(default="")) -> UserContext:
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid authorization token.",
        )

    token = authorization.replace("Bearer ", "", 1).strip()
    user = TOKEN_STORE.get(token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization token.",
        )
    return user


def authorize_patient_access(
    patient_id: str,
    user: UserContext = Depends(require_user),
) -> UserContext:
    if user.role == "patient" and user.patient_id != patient_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Patients can only access their own discharge plan.",
        )
    return user
