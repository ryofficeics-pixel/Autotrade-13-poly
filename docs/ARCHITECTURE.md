# Architecture

Modular monolith, Python backend + React/TypeScript frontend, SQLite, localhost. Rationale in [DECISIONS](DECISIONS.md) (ADR-001…).

## Context
```mermaid
flowchart LR
  Op[Operator browser] -->|127.0.0.1 HTTP/WS, operator token| API
  subgraph Host[Windows 10 host - one process group]
    API[FastAPI api layer] --> Core
    subgraph Core[Engine - modular monolith]
      MD[market_data] --> MDISC[market_discovery]
      MDISC --> PROB[probability]
      PROB --> STRAT[strategies]
      STRAT -->|Intent| RISK[risk gateway]
      RISK -->|Approved Order| EXEC[execution]
      EXEC --> PAPER[paper adapter]
      EXEC --> LIVE[live adapter]
      EXEC --> PORT[portfolio / ledger]
      PORT --> SETTLE[settlement]
      PORT --> ANA[analytics]
    end
    Core --> DB[(SQLite WAL)]
    LIVE -. narrow local IPC .-> SIGNER[signer process - holds key]
  end
  MD -->|REST/WS read-only| PM[(Polymarket Gamma/CLOB/Data)]
  LIVE -->|signed orders| PM
  PROB -->|optional| LLM[(LLM provider)]
  SIGNER --> KS[(Windows Credential Manager)]
```

## Modules and dependency rules
Single Python package `src/autotrade/`. (Refinement of the kickoff tree: no separate `app/backend` + `engine/` — the backend *is* a thin API over the engine; one package avoids duplicate layers. Frontend lives in `web/`.)

| Module | Responsibility | May import | Must NOT import |
|---|---|---|---|
| `core` | money, clock, ids, config models, errors | — | anything else |
| `storage` | SQLite, migrations, repositories | core | business modules |
| `market_data` | Gamma/CLOB/Data clients, WS, rate budget, snapshots | core, storage | strategies, risk |
| `market_discovery` | filters, scoring, correlation, opportunity ranking | core, market_data | execution |
| `probability` | forecasters, evidence store, validators, calibration | core, storage, market_data | strategies, risk, execution |
| `strategies` | independent strategy versions → Intents | core, probability, market_discovery (read) | **risk, execution, ledger writes** |
| `ev` | net-EV + sizing math (pure) | core | I/O |
| `risk` | policy, limits, breakers, kill switch → Decisions | core, ledger (read) | **strategies, probability, AI** |
| `execution` | order state machine, idempotency, adapter port | core, risk (decisions only), ledger | strategies |
| `execution.paper` / `execution.live` | adapters implementing one `BrokerPort` | execution | each other |
| `portfolio` | ledger (double-entry), positions, marks, reconciliation | core, storage | strategies |
| `settlement` | resolution detection, redemption/payout | core, portfolio, market_data | strategies |
| `analytics` | scoring, P&L attribution, experiments | core, storage (read) | execution |
| `agents` | LLM adapters, prompt/tool guards, MCP (optional) | probability (write forecasts), strategies (propose) | risk, execution, policy store |
| `api` | REST/WS, auth, read models, operator commands | all via services | logic |
| `ops` | health, backup, lock, logging | core, storage | — |

Enforced in CI with import-linter (contracts committed with M1). `broker.place()` requires a `risk_decision_id` (FK + code check).

## Process model
- `autotrade run` starts: asyncio engine loop (scheduler), FastAPI (uvicorn) on 127.0.0.1, and in LIVE mode only a **signer subprocess**. A lock file prevents two engines on one data dir.
- Single writer: the engine process owns DB writes; the API issues commands through the engine's service layer (no second writer).
- The browser is never authoritative; engine runs with no UI (INV-16).

## Lifecycles
```mermaid
stateDiagram-v2
  [*] --> Created: intent approved
  Created --> Submitting: persisted w/ client_order_id
  Submitting --> Open: ack (live) / accepted (paper)
  Submitting --> Unknown: timeout/network fail
  Unknown --> Open: reconcile finds it
  Unknown --> Rejected: reconcile proves absent
  Open --> PartiallyFilled: fill
  PartiallyFilled --> Filled
  Open --> Filled
  Open --> CancelRequested
  PartiallyFilled --> CancelRequested
  CancelRequested --> Cancelled
  CancelRequested --> Filled: filled before cancel
  Open --> Expired: GTD
  Created --> Rejected: adapter refusal
  Filled --> [*]
  Cancelled --> [*]
  Expired --> [*]
  Rejected --> [*]
```
`Unknown` is a first-class state: no new order for that market until reconciled.

Market lifecycle: `DISCOVERED → ELIGIBLE → WATCHED → TRADABLE → CLOSED(trading ended) → PROPOSED(UMA) → DISPUTED? → RESOLVED → SETTLED`. Position lifecycle: `OPENING → OPEN → REDUCING → CLOSED | AWAITING_RESOLUTION → REDEEMABLE → SETTLED`. Settlement requires `closed && umaResolutionStatus=resolved && prices exactly 0/1` ([UPSTREAM-AUDIT](UPSTREAM-AUDIT.md) verified fact) — never a closing price alone.

## Failure recovery
| Failure | Behaviour |
|---|---|
| Crash/restart | Replay: load open orders, positions; mark all live orders `Unknown`, reconcile with exchange before trading; risk halts persist (INV-17) |
| Stale/missing data | Block new entries on affected market; never fill paper on stale snapshot |
| Network after submit | Order → `Unknown`; query by `client_order_id`/open orders; never blind retry |
| DB write failure mid-settlement | Single transaction; rollback; retry idempotently (settlement keyed by condition+outcome) |
| API 429/5xx | Backoff with jitter, honour `Retry-After`, degrade scan breadth before verification |
| LLM malformed output | Rejected by schema validator; logged; no forecast stored |

## Frontend
React + TypeScript + Vite, built to static files served by FastAPI (no Node at runtime). Pages: Dashboard, Market explorer/detail, Probability analysis, Strategy lab, Portfolio, Orders, Performance, Backtesting, Configuration (read-mostly), Security & live controls, Audit log. A persistent mode banner: **PAPER** (blue, "SIMULATED") vs **LIVE** (red, "REAL FUNDS"); all money cells carry a mode badge; paper/live never share a chart axis. Live-control actions require the operator token and typed confirmation.

## Out of scope for v1
Redis, Docker, Postgres, Kubernetes, microservices, cloud hosting (add only with a documented requirement in [DECISIONS](DECISIONS.md)).

## System invariants (each needs code enforcement + a regression test)
| ID | Invariant |
|---|---|
| INV-01 | No paper fill uses a book older than `book_max_age_s` |
| INV-02 | Every order carries an APPROVED/SHRUNK risk decision whose parameters match |
| INV-03 | `risk` imports no strategy/probability/agent code |
| INV-04 | Policy and frozen strategy/model versions change only by operator action/new version |
| INV-05 | Daily-loss and drawdown include unrealized losses (executable-value marks) |
| INV-06 | Unknown/ambiguous resolution never pays out |
| INV-07 | Fills/backtests include fees, spread, slippage; partial fills supported |
| INV-08 | Each fill and each resolution posts to the ledger exactly once (unique keys) |
| INV-09 | Ledger transactions sum to zero; cash ≥ 0; no leverage/short |
| INV-10 | Forecasts and evidence are immutable and precede outcomes |
| INV-11 | Paper and live accounts never mix in balances, P&L or charts |
| INV-12 | No secret in repo, DB, logs or prompts |
| INV-13 | Agents cannot reach operator routes, signer or policy writers |
| INV-14 | Financial/audit tables are append-only; retention never touches them |
| INV-15 | Stale/missing/conflicting data blocks entries (fail closed) |
| INV-16 | Browser state is never authoritative |
| INV-17 | Risk halts persist across restart until operator resume |
| INV-18 | Every order traces to snapshot → forecast → strategy version → EV → decision |
| INV-19 | `Unknown` order state blocks new orders on that market until reconciled |
| INV-20 | LIVE never starts with unset bankroll, PROVISIONAL policy, failed geoblock/eligibility, or unreconciled state |
| INV-21 | Unexplained reconciliation difference halts LIVE entries |
