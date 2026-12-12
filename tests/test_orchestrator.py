import pytest
from council.orchestrator import CouncilOrchestrator
from council.providers import MockProvider

@pytest.mark.asyncio
async def test_deliberation_has_agents_and_synthesis():
    result = await CouncilOrchestrator(MockProvider(), 2).deliberate(
        "Should we run a limited pilot?", "Small team", 2
    )
    assert result.id
    assert result.rounds == 2
    assert len(result.contributions) == 9
    assert result.provider == "mock"
    assert 0 <= result.consensus_level <= 1
    assert result.answer
