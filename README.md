# Council of Minds

A modular multi-agent deliberation and decision-support application. A set of specialist agents independently analyze a question, exchange peer perspectives over multiple rounds, and produce a final synthesis that retains meaningful disagreement.

**This is a reference implementation and learning project.** It is not a fact-verification engine. The mock provider is deterministic and offline; real provider responses depend on the selected model and API.

## Features

- Specialist roles: Analyst, Skeptic, Creative Strategist, Pragmatist and Synthesizer.
- Multi-round deliberation with peer perspectives passed into subsequent rounds.
- Evidence notes, concerns and per-agent confidence.
- Final synthesis, dissent extraction and transparent heuristic consensus score.
- Provider adapters: offline mock, OpenAI-compatible API, Anthropic and Gemini.
- FastAPI backend, dark interactive dashboard and SQLite history.
- Evaluation harness, tests, typed request/response schemas and configurable settings.

## Requirements

- Python 3.12 (recommended; supported range 3.12 to 3.13)
- Internet only when using hosted model providers.
- No local GPU or local model download required.

## Quick start (macOS)

```bash
cd Council-Of-Minds
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
cp .env.example .env
```

The default provider is `mock`, so the app works without API keys:

```bash
uvicorn council.main:app --reload
```

Open http://127.0.0.1:8000

## Configure a real model

Edit `.env` and select one provider:

```dotenv
COUNCIL_PROVIDER=openai
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
```

Or set `COUNCIL_PROVIDER=anthropic` and `ANTHROPIC_API_KEY`, or `COUNCIL_PROVIDER=gemini` and `GEMINI_API_KEY`.

Keys belong only in `.env`. Never commit `.env`; `.gitignore` excludes it. Provider/model names and pricing change, so check the provider's current documentation and account before use. OpenAI-compatible gateways can be configured with `OPENAI_BASE_URL`.

## API

- `GET /api/health`
- `GET /api/history`
- `GET /api/history/{id}`
- `POST /api/deliberate`

Example:

```bash
curl -X POST http://127.0.0.1:8000/api/deliberate \
  -H 'Content-Type: application/json' \
  -d '{"question":"Should a small team build or buy its analytics stack?","context":"Four engineers, limited budget","rounds":2}'
```

## Tests and evaluation

```bash
pytest
python -m council.evaluation --dataset configs/evaluation_set.json
```

Evaluation output includes mean confidence and consensus heuristic. These are descriptive metrics, not accuracy scores. Build a labeled benchmark set and human-review rubric before using them to compare models.

## Architecture

```text
Browser dashboard
       |
       v
FastAPI routes ---- SQLite history + notes
       |
       v
CouncilOrchestrator
  |    |    |    |
  v    v    v    v
Analyst Skeptic Creative Pragmatist
       |
       v
Peer review rounds
       |
       v
Synthesizer
       |
       v
DeliberationResult
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and [docs/ROADMAP.md](docs/ROADMAP.md).

## Important limitations

1. **Consensus is heuristic.** The current score blends exact-position agreement and mean self-reported confidence. It is not calibrated and should not be interpreted as truth probability.
2. **Evidence is not independently verified.** Agents are instructed not to invent citations, but provider output can still be wrong. Evidence strings are notes, not verified sources.
3. **Mock mode is a product/demo scaffold.** It proves the application flow, not model intelligence or genuine adversarial reasoning.
4. **One provider instance is shared across agents.** Provider diversity can be added as an experiment; different role prompts alone do not guarantee independent reasoning.
5. **SQLite is suitable for local development.** Production deployment needs authentication, rate limiting, secrets management, observability and stronger persistence controls.

## GitHub

```bash
git init
git add .
git commit -m "Build Council of Minds reference implementation"
```

Review the files, replace demo copy, add your own experiments and document what you personally changed before publishing.
