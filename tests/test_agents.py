import pytest
from council.agents import Agent
from council.providers import MockProvider

@pytest.mark.asyncio
async def test_agent_returns_structured_contribution():
    result = await Agent("analyst", MockProvider()).contribute("How should we choose?", "", 1)
    assert result.agent == "Analyst"
    assert 0 <= result.confidence <= 1
    assert result.position
