# Research and engineering roadmap

## Phase 1: reliability
- Add request IDs, structured logs, retries with bounded backoff and provider timeout controls.
- Add API authentication, rate limits, CORS policy and deployment configuration.
- Add schema validation/retry for malformed model responses.

## Phase 2: stronger deliberation
- Add claim extraction and explicit claim-to-evidence mapping.
- Separate factual claims, assumptions, values and recommendations.
- Add targeted rebuttal: each agent must respond to at least one peer claim.
- Add a stopping criterion based on marginal information gain.

## Phase 3: evaluation
- Create a human-reviewed benchmark with decision tasks and scoring rubrics.
- Measure factuality, calibration, coverage, diversity, cost, latency and decision usefulness.
- Compare single-agent, independent-agent and debate conditions.
- Run ablations for role count, round count and provider diversity.

## Phase 4: memory and retrieval
- Add project-scoped memory with explicit user controls and retention policy.
- Add optional retrieval over user-provided documents with source references.
- Keep retrieved evidence separate from model-generated reasoning.

## Phase 5: productization
- Add streaming events, session management, export and comparison views.
- Add persistent user accounts and a production database only when needed.
