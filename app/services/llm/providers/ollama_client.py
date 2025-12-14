from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

import httpx

from app.core.errors import BadRequestError
from app.core.settings import get_settings


@dataclass(frozen=True)
class LLMResponse:
    text: str
    raw: dict[str, Any]


class OllamaClient:
    """
    Minimal Ollama HTTP client.

    Uses:
      POST /api/generate  (simple prompt)
    """

    def __init__(self, base_url: Optional[str] = None, model: Optional[str] = None) -> None:
        s = get_settings()
        self.base_url = (base_url or s.ollama_base_url).rstrip("/")
        self.model = model or s.ollama_model
        self.timeout = 90.0

    def generate(
        self,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.2,
        top_p: float = 0.9,
        max_tokens: int = 800,
    ) -> LLMResponse:
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system or "",
            "stream": False,
            "options": {
                "temperature": float(temperature),
                "top_p": float(top_p),
                # Ollama uses num_predict
                "num_predict": int(max_tokens),
            },
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                r = client.post(url, json=payload)
                r.raise_for_status()
                data = r.json()
        except Exception as e:
            raise BadRequestError(
                "Failed to call Ollama. Is Ollama running on your machine?",
                details={"error": str(e), "base_url": self.base_url, "model": self.model},
            )

        # Ollama returns {"response": "...", ...}
        return LLMResponse(text=str(data.get("response", "")).strip(), raw=data)

    def healthcheck(self) -> bool:
        try:
            with httpx.Client(timeout=5.0) as client:
                r = client.get(f"{self.base_url}/api/tags")
                return r.status_code == 200
        except Exception:
            return False
