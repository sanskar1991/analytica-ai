from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from app.core.errors import BadRequestError


@dataclass(frozen=True)
class LLMResponse:
    text: str
    raw: dict[str, Any]


class VLLMClient:
    """
    Minimal client for a vLLM server exposing OpenAI-compatible /v1/completions.
    """

    def __init__(self, base_url: str, model: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = 90.0

    def generate(self, prompt: str, temperature: float = 0.2, max_tokens: int = 800) -> LLMResponse:
        url = f"{self.base_url}/v1/completions"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "temperature": float(temperature),
            "max_tokens": int(max_tokens),
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                r = client.post(url, json=payload)
                r.raise_for_status()
                data = r.json()
        except Exception as e:
            raise BadRequestError(
                "Failed to call vLLM server.",
                details={"error": str(e), "base_url": self.base_url, "model": self.model},
            )

        text = ""
        if "choices" in data and data["choices"]:
            text = str(data["choices"][0].get("text", ""))
        return LLMResponse(text=text.strip(), raw=data)
