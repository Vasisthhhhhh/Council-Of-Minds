from __future__ import annotations
import json
from .schemas import AgentContribution

ROLE_PROMPTS = {
    "analyst": ("Analyst", "You are the Analyst. Decompose the problem, distinguish facts from assumptions, "
                "and reason carefully. Be explicit about uncertainty."),
    "skeptic": ("Skeptic", "You are the Skeptic and critic. Search for weak assumptions, counterexamples, "
                "risks and missing evidence. Challenge claims constructively."),
    "creative": ("Creative Strategist", "You are the Creative Strategist. Generate non-obvious alternatives, "
                 "experiments and options while distinguishing speculation from fact."),
    "pragmatist": ("Pragmatist", "You are the Pragmatist. Focus on feasibility, cost, constraints, sequencing "
                   "and a concrete next step."),
    "synthesizer": ("Synthesizer", "You are the Synthesizer. Integrate competing views, preserve valid dissent, "
                    "and make a balanced recommendation.")
}

def _extract_json(raw: str) -> dict:
    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        start, end = raw.find("{"), raw.rfind("}")
        if start >= 0 and end > start:
            return json.loads(raw[start:end+1])
        raise ValueError("Provider did not return valid JSON.")

class Agent:
    def __init__(self, role: str, provider):
        if role not in ROLE_PROMPTS:
            raise ValueError(f"Unknown role: {role}")
        self.role = role
        self.name, self.system = ROLE_PROMPTS[role]
        self.provider = provider

    async def contribute(self, question: str, context: str, round_number: int,
                         previous: list[dict] | None = None) -> AgentContribution:
        prompt = f"""Return ONLY valid JSON with keys: position, reasoning, evidence (array),
concerns (array), confidence (number from 0 to 1).
Question: {question}
User context: {context or 'None supplied'}
Round: {round_number}
Other perspectives so far: {json.dumps(previous or [], ensure_ascii=False)[:9000]}
Do not invent citations, studies, URLs, statistics or facts. If evidence is unavailable, say so."""
        raw = await self.provider.generate(self.system, prompt)
        try:
            data = _extract_json(raw)
        except Exception:
            data = {"position": "Unable to parse model response",
                    "reasoning": raw[:3000], "evidence": [],
                    "concerns": ["Provider response was not structured JSON."], "confidence": 0.25}
        confidence = max(0.0, min(1.0, float(data.get("confidence", 0.5))))
        return AgentContribution(
            agent=self.name, role=self.role, round_number=round_number,
            position=str(data.get("position", "")),
            reasoning=str(data.get("reasoning", "")),
            evidence=[str(x) for x in data.get("evidence", [])],
            concerns=[str(x) for x in data.get("concerns", [])],
            confidence=confidence
        )
