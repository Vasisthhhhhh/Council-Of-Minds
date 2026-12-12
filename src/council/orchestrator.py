from __future__ import annotations
import asyncio
from collections import Counter
from uuid import uuid4
from .agents import Agent, ROLE_PROMPTS
from .schemas import DeliberationResult

class CouncilOrchestrator:
    def __init__(self, provider, max_rounds: int = 2):
        self.provider, self.max_rounds = provider, max_rounds

    async def deliberate(self, question: str, context: str = "", rounds: int = 2,
                         roles: list[str] | None = None) -> DeliberationResult:
        roles = roles or ["analyst", "skeptic", "creative", "pragmatist"]
        rounds = min(max(1, rounds), self.max_rounds, 4)
        contributions = []
        previous = []
        for round_no in range(1, rounds + 1):
            agents = [Agent(role, self.provider) for role in roles]
            batch = await asyncio.gather(*[
                agent.contribute(question, context, round_no, previous)
                for agent in agents
            ])
            contributions.extend(batch)
            previous = [c.model_dump() for c in batch]
        final_agent = Agent("synthesizer", self.provider)
        synthesis = await final_agent.contribute(question, context, rounds + 1, previous)
        contributions.append(synthesis)

        # Consensus is a transparent heuristic, not a claim of objective truth.
        normalized = [c.position.lower().strip() for c in contributions if c.role != "synthesizer"]
        counts = Counter(normalized)
        agreement = (counts.most_common(1)[0][1] / len(normalized)) if normalized else 0.0
        mean_conf = sum(c.confidence for c in contributions) / max(1, len(contributions))
        consensus = round(0.55 * agreement + 0.45 * mean_conf, 3)
        confidence = round(mean_conf, 3)
        dissent = list(dict.fromkeys(
            c.position for c in contributions if c.role == "skeptic" or
            (c.role != "synthesizer" and c.position.lower().strip() !=
             (counts.most_common(1)[0][0] if counts else ""))
        ))
        answer = synthesis.reasoning.strip() or synthesis.position
        return DeliberationResult(
            id=str(uuid4()), question=question, answer=answer, confidence=confidence,
            consensus_level=consensus, dissent=dissent, contributions=contributions,
            provider=self.provider.name, rounds=rounds
        )
