# Decisions

ADR log (short form). Status: Accepted (A), Proposed (P — operator may veto), Open.

| ADR | Decision | Rationale | Status |
|---|---|---|---|
| 001 | Modular monolith, single Python package `src/autotrade/`, frontend in `web/` | One operator, one machine; boundaries enforced by import-linter, not processes | A |
| 002 | Refine kickoff tree: no separate `app/backend` + `engine/`; `data/` untracked runtime dir (gitignored), `config/` only templates | Avoid duplicate layers; keep secrets/data out of Git | P |
| 003 | Python 3.12 + FastAPI + uvicorn; React+TS+Vite frontend served as static build | Operator preference; Python ecosystem for quant/LLM | A |
| 004 | SQLite (stdlib `sqlite3`), WAL, hand-written numbered SQL migrations, no ORM | Lean; auditability; fewer deps. Revisit only if schema complexity demands | P |
| 005 | Integer micro-unit money; Decimal only at I/O boundary | Upstream used floats → rounding drift; ledger must balance | A |
| 006 | Double-entry append-only ledger; separate `core.db` / `market.db` | Retention never touches financial data | A |
| 007 | Strategy → Intent → Risk Decision → Order pipeline; `orders.risk_decision_id NOT NULL` | Risk independence enforced structurally | A |
| 008 | AI cannot write policy; operator-token vs agent-token; policy immutable+hashed | Autonomy within hard boundaries | A |
| 009 | LIVE signing inside an isolated signer process wrapping the **official SDK**; no hand-rolled EIP-712 unless SDK unsuitable | Security + correctness; Protocol V2/Deposit Wallet churn | P |
| 010 | Do not fork upstream; port `orderbook` math + parser quirks (MIT), rewrite the rest | See [UPSTREAM-AUDIT](UPSTREAM-AUDIT.md) | A |
| 011 | Paper limit orders use a queue model, not fill-on-touch | Upstream optimistic bias | A |
| 012 | Forecasts immutable; calibration walk-forward; LLM confidence ignored | Anti-fabrication, honest scoring | A |
| 013 | Kelly: fractional (default ¼), uses `p_lo`; config rejects k > 0.5 | Ruin-risk control | A |
| 014 | Windows secrets: `keyring` (Credential Manager) | Native, per-user DPAPI | P |
| 015 | MCP: optional, read+propose only, M10+ | Upstream exposes execution — rejected | P |
| 016 | No Docker/Redis/Postgres/K8s | NFR-01 | A |
| 017 | Playwright adopted for e2e from M6 (dev-only); Superpowers not vendored | Real value only for UI e2e; skills live in developer's agent env | P |
| 018 | Shutdown ≠ liquidation: four distinct policies | Brief §5 | A |

## Open decisions
| ID | Question | Needed by | Default if unanswered |
|---|---|---|---|
| OD-01 | Repository license (none/MIT/proprietary). Adapted upstream code is MIT and requires notice. | M1 | No LICENSE file (all rights reserved) + `THIRD_PARTY_NOTICES.md` |
| OD-02 | Operator jurisdiction / LIVE intent timeline | M9 | LIVE stays off; geoblock check decides |
| OD-03 | LLM provider(s), monthly budget, whether evidence fetch from web is allowed | M5 | LLM disabled; statistical + baseline only |
| OD-04 | Paper virtual bankroll amount | M1 | 1,000 USD example in config |
| OD-05 | Approve PROVISIONAL risk defaults (RL-01…RL-20) | before any LIVE; PAPER may use defaults | Defaults, flagged PROVISIONAL |
| OD-06 | Confirm Python 3.12 / Node 20 on the Windows machine | M1 | assume |
| OD-07 | Category allow-list (e.g., exclude sports/crypto-5m?) | M2 | all non-ambiguous |
| OD-08 | Independent reviewer for financial logic and pre-M9 audit | M8 | operator |
| OD-09 | Wallet type for LIVE (Deposit Wallet vs proxy/EOA) and funding amount | M9 | undecided |
| OD-10 | Who merges to `main` (agent pushes only to feature branches) | now | operator PR merge |
