from datetime import datetime, timezone
from pydantic import BaseModel, Field
from typing import Literal

AgentRole = Literal["analyst", "skeptic", "creative", "pragmatist", "synthesizer"]

class DeliberationRequest(BaseModel):
    question: str = Field(min_length=8, max_length=5000)
    context: str = Field(default="", max_length=12000)
    rounds: int = Field(default=2, ge=1, le=4)
    provider: str | None = None
    agents: list[AgentRole] = Field(
        default_factory=lambda: ["analyst", "skeptic", "creative", "pragmatist"]
    )

class AgentContribution(BaseModel):
    agent: str
    role: str
    round_number: int
    position: str
    reasoning: str
    evidence: list[str] = Field(default_factory=list)
    concerns: list[str] = Field(default_factory=list)
    confidence: float = Field(ge=0, le=1)

class DeliberationResult(BaseModel):
    id: str
    question: str
    answer: str
    confidence: float
    consensus_level: float
    dissent: list[str]
    contributions: list[AgentContribution]
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    provider: str
    rounds: int
