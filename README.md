# Autotrade-13-Poly

Personal, local-first **Polymarket intelligence and trading engine**: discovers markets, estimates probabilities independently of the market price, computes net expected value, sizes positions, executes, manages and audits itself — in **PAPER** (real data, simulated fills) or **LIVE** (real money, operator-gated) mode.

> **Status: Phase 0 — documentation only. No application code exists.** Implementation starts only after the operator approves the documentation set and [ROADMAP](docs/ROADMAP.md) milestone M1. Current state: [docs/STATUS.md](docs/STATUS.md).

## Fixed operator decisions
| Item | Value |
|---|---|
| Modes | PAPER + LIVE, one strategy/risk stack, separate execution adapters |
| AI authority | Autonomous *within* operator-set policy; no per-order approval after live activation |
| Bankroll | **Undecided** — configurable; paper uses virtual capital; LIVE stays disabled until configured and activated by the operator |
| Currency / env | USD (pUSD collateral) · Windows 10 · localhost · browser UI · SQLite |
| Source of truth | This repository (Markdown) |

## Non-negotiables
1. Risk engine is independent of strategies and of AI; AI cannot change limits, bankroll, kill switch, eligibility checks or live state. → [AI-GOVERNANCE](docs/AI-GOVERNANCE.md), [RISK-MANAGEMENT](docs/RISK-MANAGEMENT.md)
2. Forecast ≠ confidence ≠ evidence quality ≠ expected value. Forecasts are recorded before outcomes. → [PROBABILITY-ENGINE](docs/PROBABILITY-ENGINE.md)
3. Fail closed on stale, missing or conflicting data.
4. Never bypass geographic/account/platform restrictions. If LIVE is unavailable, PAPER stays fully functional. → [LIVE-EXECUTION](docs/LIVE-EXECUTION.md)
5. No claim of profitability without statistically defensible evidence. → [PERFORMANCE-ANALYTICS](docs/PERFORMANCE-ANALYTICS.md)
6. No secrets in Git. → [SECURITY](docs/SECURITY.md)

## Start here
[docs/00-START-HERE.md](docs/00-START-HERE.md) is the index and reading order. Open decisions needing the operator: [docs/DECISIONS.md](docs/DECISIONS.md#open-decisions).

Docs are plain GitHub-flavored Markdown with Mermaid; relative links also work as Obsidian wiki navigation (open the repo folder as a vault). Check links: `python scripts/check_docs.py`.
