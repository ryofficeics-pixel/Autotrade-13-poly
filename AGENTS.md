# AGENTS.md — binding rules for AI agents working on this repository

Detail: [docs/AI-GOVERNANCE.md](docs/AI-GOVERNANCE.md). This is the short binding summary. `CLAUDE.md` points here.

## Phase gate
Current phase: **0 — documentation only** (see [docs/STATUS.md](docs/STATUS.md)). Do not write application code, install runtime dependencies, add migrations, or touch wallets/signing until the operator approves the next milestone in [docs/ROADMAP.md](docs/ROADMAP.md).

## Hard prohibitions (any phase)
1. Never change risk limits, bankroll, kill-switch, eligibility checks or live activation state, in code, config or data. Those are operator-only ([docs/RISK-MANAGEMENT.md](docs/RISK-MANAGEMENT.md)).
2. Never make the risk engine import strategy/AI code. Never bypass it.
3. Never commit secrets; never put private keys in code, config, logs or prompts.
4. Never use real money in tests. LIVE code paths run only against mocks until M9 operator sign-off.
5. Never bypass geographic, account or platform restrictions.
6. Never skip/disable a test to get green; never report a test as passing unless it ran.
7. Never add a dependency without an entry in [research/REPOSITORIES.md](research/REPOSITORIES.md) (reason, license, maintenance).
8. Never change DB schema without a numbered migration; never delete financial records.
9. Never claim profitability, edge or calibration without the evidence defined in [docs/PERFORMANCE-ANALYTICS.md](docs/PERFORMANCE-ANALYTICS.md).
10. Never overwrite a frozen strategy/model version; create a new version.

## Conventions
- Money = integer micro-units (1e-6 USD / share), never floats. Time = UTC, injected clock.
- Paper and live share strategy+risk code; only adapters differ.
- Docs are memory: update [docs/STATUS.md](docs/STATUS.md) and [CHANGELOG.md](CHANGELOG.md) in the same commit as the change.
- Report facts: what ran, what passed, what didn't. Unknown → "insufficient data".
