from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    assistant_provider_mode: str
    openai_api_key: str | None
    openai_model: str
    openai_base_url: str
    ai_timeout_seconds: float



def get_settings() -> Settings:
    return Settings(
        assistant_provider_mode=os.getenv("ASSISTANT_PROVIDER_MODE", "auto").lower(),
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        openai_base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        ai_timeout_seconds=float(os.getenv("AI_REQUEST_TIMEOUT_SECONDS", "15")),
    )
