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


class LlamaCppClient:
    """
    Client for llama.cpp server (OpenAI-like or /completion style varies by server).
    This implementation targets llama.cpp's /completion endpoint (common).
    """

    def __init__(self, base_url: Optional[str] = None) -> None:
        s = get_settings()
        self.base_url = (base_url or s.llamacpp_base_url).rstrip("/")
        self.timeout = 90.0

    def generate(
        self,
        prompt: str,
        temperature: float = 0.2,
        top_p: float = 0.9,
        max_tokens: int = 800,
    ) -> LLMResponse:
        url = f"{self.base_url}/completion"
        payload = {
            "prompt": prompt,
            "temperature": float(temperature),
            "top_p": float(top_p),
            "n_predict": int(max_tokens),
            "stream": False,
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                r = client.post(url, json=payload)
                r.raise_for_status()
                data = r.json()
        except Exception as e:
            raise BadRequestError(
                "Failed to call llama.cpp server.",
                details={"error": str(e), "base_url": self.base_url},
            )

        # Often returns {"content": "..."} or {"choices":[{"text": "..."}]}
        text = ""
        if "content" in data:
            text = str(data.get("content", ""))
        elif "choices" in data and data["choices"]:
            text = str(data["choices"][0].get("text", ""))
        return LLMResponse(text=text.strip(), raw=data)

    def healthcheck(self) -> bool:
        try:
            with httpx.Client(timeout=5.0) as client:
                r = client.get(f"{self.base_url}/health")
                return r.status_code == 200
        except Exception:
            return False
