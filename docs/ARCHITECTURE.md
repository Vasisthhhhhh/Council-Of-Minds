# Architecture and design notes

## Request lifecycle

1. `DeliberationRequest` validates question, context, provider override, rounds and agent roles.
2. FastAPI selects a provider using `build_provider`.
3. `CouncilOrchestrator` creates role-specific `Agent` objects.
4. Each round runs the selected agents concurrently with `asyncio.gather`.
5. Round outputs are serialized into a compact peer-perspective payload for the next round.
6. The Synthesizer reviews the accumulated contributions.
7. A `DeliberationResult` is returned and persisted by `HistoryStore`.

## Key abstractions

- `ModelProvider`: async text-generation contract.
- Provider adapters: translate that contract into provider-specific HTTP requests.
- `Agent`: owns a role prompt and converts provider output into a validated contribution.
- `CouncilOrchestrator`: owns deliberation sequencing and consensus calculation.
- `HistoryStore`: persists complete results and user notes in SQLite.
- Pydantic schemas: define the API boundary and constrain values.

## Why a provider abstraction?

The orchestration layer should not know the request format of each model vendor. Each adapter implements `generate(system, prompt)`. This keeps provider-specific HTTP details out of agent and debate logic.

## Consensus score

The baseline computes:
`0.55 * exact_position_agreement + 0.45 * mean_self_reported_confidence`

This is deliberately labeled a heuristic. Exact wording is a weak proxy for semantic agreement, and confidence is self-reported. A serious next iteration should use semantic clustering, calibrated confidence, claim-level evidence checks and human-rated benchmark data.

## Security notes

- Secrets are loaded from environment variables.
- `.env` is ignored by Git.
- The local API has no authentication and should not be exposed publicly as-is.
- User-provided context is passed to model providers; do not submit sensitive information unless the provider and your settings are appropriate.
