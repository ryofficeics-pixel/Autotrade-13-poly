# Requirements

IDs are referenced by tests and the [ROADMAP](ROADMAP.md). Priority: M=must, S=should, C=could. "LIVE" items are gated by [LIVE-EXECUTION](LIVE-EXECUTION.md).

## Functional
| ID | Requirement | Pri | Doc |
|---|---|---|---|
| FR-01 | Discover active markets/events via Gamma with category tags, filters, keyset pagination | M | [MARKET-INTELLIGENCE](MARKET-INTELLIGENCE.md) |
| FR-02 | Quality pre-filter (liquidity, spread, volume, time-to-resolution) before deeper scanning | M | same |
| FR-03 | Order books via CLOB REST; WebSocket for watched tokens; historical snapshots stored | M | [API-INTEGRATION](API-INTEGRATION.md) |
| FR-04 | Detect unusual activity, correlated markets, rank opportunities | S | MARKET-INTELLIGENCE |
| FR-05 | Forecast record with all fields in [PROBABILITY-ENGINE](PROBABILITY-ENGINE.md#forecast-record); immutable | M | PROBABILITY-ENGINE |
| FR-06 | Evidence must be fetched+hashed; LLM cannot invent evidence or self-declare confidence | M | PROBABILITY-ENGINE |
| FR-07 | Calibration + scoring (Brier, log loss, calibration curve, baselines) | M | PERFORMANCE-ANALYTICS |
| FR-08 | Independent, versioned strategies (8 initial candidates) with enable/disable | M | [STRATEGY-ENGINE](STRATEGY-ENGINE.md) |
| FR-09 | Explainable net-EV calculation per intent (fee, spread, slippage, fill prob, time) | M | STRATEGY-ENGINE |
| FR-10 | Sizing: fractional Kelly (default ¼), fixed fractional, per-market/event/portfolio caps, correlation-aware, reserve | M | [CAPITAL-ALLOCATION](CAPITAL-ALLOCATION.md) |
| FR-11 | Deterministic risk gateway; all limits configurable; kill switch | M | [RISK-MANAGEMENT](RISK-MANAGEMENT.md) |
| FR-12 | Autonomous order lifecycle: place, amend (cancel/replace), cancel, close, settle | M | [PAPER-TRADING](PAPER-TRADING.md) |
| FR-13 | Paper broker with configurable fill assumptions; full history | M | PAPER-TRADING |
| FR-14 | LIVE adapter: auth, signing (isolated), submit/cancel, reconcile, idempotency | M (M9) | LIVE-EXECUTION |
| FR-15 | Geographic/eligibility check before activation and periodically | M | LIVE-EXECUTION |
| FR-16 | Performance analytics by strategy/category/prob-range/liquidity/model version | M | PERFORMANCE-ANALYTICS |
| FR-17 | Strategy/model changes versioned, backtested, forward-tested, promoted by explicit criteria | M | PERFORMANCE-ANALYTICS |
| FR-18 | Backtesting with point-in-time data and the same risk+broker code | S | [TESTING](TESTING.md) |
| FR-19 | Browser dashboard (pages in [ARCHITECTURE](ARCHITECTURE.md#frontend)), paper/live visually distinct | M | ARCHITECTURE |
| FR-20 | Audit log of every decision, order, config change | M | [DATABASE-SCHEMA](DATABASE-SCHEMA.md) |
| FR-21 | Optional MCP server: read + propose only, never execute | C | AI-GOVERNANCE |

## Non-functional
| ID | Requirement |
|---|---|
| NFR-01 | Windows 10, localhost-only bind (127.0.0.1), one-command start, no Docker/Redis/Postgres |
| NFR-02 | SQLite WAL, explicit numbered migrations, transactional accounting, backup before migrate |
| NFR-03 | Integer-unit money; ledger balances; every fill posts exactly once |
| NFR-04 | Engine runs without the browser; restart-safe; crash recovery reconciles state |
| NFR-05 | Fail closed on stale/unknown data; staleness limits configurable |
| NFR-06 | Secrets only in OS secret store; never in repo/logs/prompts |
| NFR-07 | Deterministic, injectable clock; reproducible test fixtures |
| NFR-08 | Respect documented API rate limits with client-side budgeting |
| NFR-09 | Lean: each dependency justified in [REPOSITORIES](../research/REPOSITORIES.md) |

## Operator-fixed decisions (do not relitigate)
Both modes · autonomous within policy · no per-order approval after live activation · bankroll undecided/configurable · USD · Windows 10 · localhost · browser UI · SQLite · Markdown docs · GitHub as source of truth.
