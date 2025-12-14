"""
LLM layer (free/local):

- Loads prompt templates from app/services/llm/prompts/
- Calls a configured provider (Ollama default)
- Produces a structured "LLM plan" that the rest of the system can execute safely

Important:
- The LLM does NOT execute computations directly.
- It only proposes allowlisted operations / chart specs.
"""
