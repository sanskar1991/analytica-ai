from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from app.core.errors import BadRequestError
from app.core.settings import get_settings
from app.services.llm.providers.ollama_client import OllamaClient
from app.services.llm.providers.llamacpp_client import LlamaCppClient
from app.services.llm.providers.vllm_client import VLLMClient
from app.services.llm.response_formatter import LLMPlan, normalize_plan, parse_llm_json


@dataclass(frozen=True)
class AgentInput:
    dataset_id: str
    question: str
    metadata_context: str  # compact context from retrieval (summary + column chunks)
    computed_context: str = ""  # any computed outputs already known (optional)


class LLMPlannerAgent:
    """
    Uses a local/free LLM to produce a structured plan (JSON).
    It does NOT run computations itself.

    Flow:
    - load system prompt
    - build prompt with dataset context + question
    - call provider
    - parse JSON -> normalized LLMPlan
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self._system_prompt = self._load_prompt("system.txt")
        self._guardrails = self._load_prompt("guardrails.txt")

    def plan(self, inp: AgentInput) -> LLMPlan:
        prompt = self._build_prompt(inp)

        raw_text = self._call_llm(prompt=prompt, system=self._system_prompt)
        obj = parse_llm_json(raw_text)
        plan = normalize_plan(obj, raw_text=raw_text)

        # If model gave nothing helpful, return safe fallback
        if not plan.final_answer and plan.intent == "unknown" and not plan.operations:
            return LLMPlan(
                intent="unknown",
                analysis="Model did not return a usable plan.",
                operations=[],
                final_answer="I couldn’t determine a safe way to answer that with the available context.",
                assumptions=[],
                chart_spec=None,
                raw_text=raw_text,
            )

        return plan

    # -----------------------------
    # Internals
    # -----------------------------
    def _call_llm(self, prompt: str, system: Optional[str]) -> str:
        provider = (self.settings.llm_provider or "ollama").strip().lower()

        # Keep generation conservative
        temperature = 0.2
        top_p = 0.9
        max_tokens = 900

        if provider == "ollama":
            client = OllamaClient()
            return client.generate(
                prompt=prompt,
                system=system,
                temperature=temperature,
                top_p=top_p,
                max_tokens=max_tokens,
            ).text

        if provider == "llamacpp":
            client = LlamaCppClient()
            # llama.cpp completion often doesn't support separate system;
            # we embed guardrails/system into the prompt.
            merged_prompt = f"{system or ''}\n\n{prompt}".strip()
            return client.generate(
                prompt=merged_prompt,
                temperature=temperature,
                top_p=top_p,
                max_tokens=max_tokens,
            ).text

        if provider == "vllm":
            # You can wire base_url/model via env later; for now use settings placeholders.
            base_url = "http://localhost:8001"
            model = "Qwen/Qwen2.5-7B-Instruct"
            client = VLLMClient(base_url=base_url, model=model)
            merged_prompt = f"{system or ''}\n\n{prompt}".strip()
            return client.generate(
                prompt=merged_prompt,
                temperature=temperature,
                max_tokens=max_tokens,
            ).text

        raise BadRequestError("Unknown LLM provider.", details={"llm_provider": provider})

    def _build_prompt(self, inp: AgentInput) -> str:
        """
        Provide the LLM with:
        - strict guardrails (again)
        - metadata context
        - already computed context (optional)
        - user question
        """
        parts: list[str] = []

        if self._guardrails:
            parts.append("GUARDRAILS (must follow):")
            parts.append(self._guardrails.strip())

        parts.append("\nDATASET CONTEXT (metadata only):")
        parts.append(inp.metadata_context.strip() if inp.metadata_context else "(no context)")

        if inp.computed_context:
            parts.append("\nCOMPUTED CONTEXT (already computed by tools):")
            parts.append(inp.computed_context.strip())

        parts.append("\nUSER QUESTION:")
        parts.append(inp.question.strip())

        parts.append("\nReturn ONLY the JSON object described in the system prompt.")
        return "\n".join(parts).strip()

    def _load_prompt(self, filename: str) -> str:
        """
        Loads prompt text from app/services/llm/prompts/<filename>
        """
        base = Path(__file__).parent
        prompt_path = base / "prompts" / filename
        try:
            return prompt_path.read_text(encoding="utf-8")
        except Exception:
            # Not fatal; we can still run with inline prompts later
            return ""
