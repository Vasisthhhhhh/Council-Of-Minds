# Build → Study → Rebuild learning guide

Study these files in order:

1. `schemas.py`: understand the data contract first.
2. `providers.py`: understand the provider interface and adapters.
3. `agents.py`: understand role prompts and parsing model output.
4. `orchestrator.py`: trace the multi-round control flow.
5. `storage.py`: inspect persistence and SQLite.
6. `main.py`: trace HTTP request to orchestration to storage.
7. `static/index.html`: follow the browser request and rendering.
8. `evaluation.py` and `tests/`: understand how behavior is checked.

## Questions you should be able to answer

- Why is the provider interface an abstract base class?
- Why do we use `asyncio.gather` for independent agents?
- What information is passed from one round into the next?
- Why is the consensus score only a heuristic?
- What happens if a provider returns malformed JSON?
- Which data is stored in SQLite?
- What would you change to verify evidence rather than merely display it?

## Rebuild exercise

Reimplement a minimal version in this order: schemas → mock provider → one agent → sequential orchestrator → synthesizer → API → history → dashboard. Then add parallel agents, multiple providers and tests. Keep a development log of your own decisions and experiments.
