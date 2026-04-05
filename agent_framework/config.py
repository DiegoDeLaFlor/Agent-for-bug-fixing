from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(slots=True)
class RuntimeConfig:
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"

    @classmethod
    def from_env(cls) -> "RuntimeConfig":
        return cls(
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        )
