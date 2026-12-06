from __future__ import annotations

from pydantic import BaseModel, Field


class AssistantAskRequest(BaseModel):
    patient_id: str = Field(min_length=1)
    question: str = Field(min_length=1, max_length=1000)


class AssistantAskResponse(BaseModel):
    assistant_name: str
    answer: str
    source: str
