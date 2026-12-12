"""Provider adapters. All adapters expose one small async generate() interface."""
from __future__ import annotations
import json
import httpx
from abc import ABC, abstractmethod

class ModelProvider(ABC):
    name = "base"
    @abstractmethod
    async def generate(self, system: str, prompt: str) -> str: ...

class MockProvider(ModelProvider):
    """Deterministic offline provider for demos, tests and first-run experience."""
    name = "mock"

    async def generate(self, system: str, prompt: str) -> str:
        p = prompt.lower()
        if "critic" in system.lower() or "skeptic" in system.lower():
            obj = {
                "position": "Proceed only with explicit safeguards",
                "reasoning": "The proposal may be useful, but its assumptions, failure modes and evaluation criteria need to be made explicit.",
                "evidence": ["The supplied context is the only available source; no external evidence was retrieved."],
                "concerns": ["Unverified assumptions", "Operational cost and failure handling", "Risk of measuring activity instead of outcomes"],
                "confidence": 0.74
            }
        elif "creative" in system.lower():
            obj = {
                "position": "Test a small, reversible pilot",
                "reasoning": "A constrained pilot can expose unexpected options while limiting downside. Compare at least two approaches rather than committing to one.",
                "evidence": ["This is a proposed experiment, not an externally verified fact."],
                "concerns": ["The pilot needs a clear stop condition"],
                "confidence": 0.70
            }
        elif "pragmat" in system.lower():
            obj = {
                "position": "Choose the lowest-risk actionable next step",
                "reasoning": "Break the decision into a small first milestone, define an owner and success metric, then review results before scaling.",
                "evidence": ["The recommendation is based on decision structure rather than external research."],
                "concerns": ["Insufficient constraints may change the recommendation"],
                "confidence": 0.78
            }
        else:
            obj = {
                "position": "Evaluate the decision using explicit criteria",
                "reasoning": "Separate known facts from assumptions, compare alternatives against the user's stated goal, and identify the most informative next action.",
                "evidence": ["No external sources were queried in offline demo mode."],
                "concerns": ["Additional context may materially change the answer"],
                "confidence": 0.76
            }
        return json.dumps(obj)

class OpenAICompatibleProvider(ModelProvider):
    name = "openai"
    def __init__(self, api_key: str, base_url: str, model: str, temperature: float = 0.3):
        self.api_key, self.base_url, self.model, self.temperature = api_key, base_url.rstrip("/"), model, temperature

    async def generate(self, system: str, prompt: str) -> str:
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY is missing. Set it in .env.")
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json={"model": self.model, "temperature": self.temperature,
                      "messages": [{"role": "system", "content": system},
                                   {"role": "user", "content": prompt}]}
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]

class AnthropicProvider(ModelProvider):
    name = "anthropic"
    def __init__(self, api_key: str, model: str):
        self.api_key, self.model = api_key, model

    async def generate(self, system: str, prompt: str) -> str:
        if not self.api_key:
            raise RuntimeError("ANTHROPIC_API_KEY is missing. Set it in .env.")
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={"x-api-key": self.api_key, "anthropic-version": "2023-06-01",
                         "content-type": "application/json"},
                json={"model": self.model, "max_tokens": 1200, "temperature": 0.3,
                      "system": system, "messages": [{"role": "user", "content": prompt}]}
            )
            response.raise_for_status()
            return response.json()["content"][0]["text"]

class GeminiProvider(ModelProvider):
    name = "gemini"
    def __init__(self, api_key: str, model: str):
        self.api_key, self.model = api_key, model

    async def generate(self, system: str, prompt: str) -> str:
        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY is missing. Set it in .env.")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(
                url, params={"key": self.api_key},
                json={"systemInstruction": {"parts": [{"text": system}]},
                      "contents": [{"parts": [{"text": prompt}]}],
                      "generationConfig": {"temperature": 0.3}}
            )
            response.raise_for_status()
            return response.json()["candidates"][0]["content"]["parts"][0]["text"]

def build_provider(name: str, settings) -> ModelProvider:
    choice = (name or settings.provider).lower()
    if choice == "mock":
        return MockProvider()
    if choice in {"openai", "openai-compatible"}:
        return OpenAICompatibleProvider(settings.openai_api_key, settings.openai_base_url,
                                        settings.openai_model, settings.temperature)
    if choice == "anthropic":
        return AnthropicProvider(settings.anthropic_api_key, settings.anthropic_model)
    if choice == "gemini":
        return GeminiProvider(settings.gemini_api_key, settings.gemini_model)
    raise ValueError(f"Unsupported provider: {choice}")
