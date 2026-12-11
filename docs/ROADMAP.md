# Roadmap

Complexity: S ≈ days, M ≈ 1–2 weeks, L ≈ 3–4 weeks (one developer + agent; rough, unvalidated). Each milestone ends with the stated acceptance criteria *demonstrated by CI output*; operator approves entry to the next.

```mermaid
flowchart LR
  M0[M0 Docs ✔] --> M1[M1 Skeleton] --> M2[M2 Market data] --> M3[M3 Ledger+Paper broker]
  M3 --> M4[M4 Risk+EV+Sizing] --> M5[M5 Probability] --> M6[M6 Strategies+UI]
  M6 --> M7[M7 Analytics+Backtest+Experiments] --> M8[M8 Hardening+long paper run]
  M8 --> M9[M9 Live adapter - gated] --> M10[M10 Optional MCP]
  M2 --> M5
  M4 --> M6
```

| M | Scope | Depends | Tests required | Acceptance | Cx | Key risks |
|---|---|---|---|---|---|---|
| M0 | Documentation (this) | — | link check | operator review ✔ pending | S | doc errors |
| M1 | Repo tooling (ruff, mypy, pytest, import-linter), `core` (money, clock, ids, errors), `storage` + migrations + backup, config/policy loader, CI on Windows+Linux, `start.bat` stub, `check_docs` in CI | M0 | unit, migration up/fresh, import contracts | fresh clone → `start` boots empty app on Windows; CI green; policy immutable test | M | Windows toolchain quirks |
| M2 | `market_data`: async Gamma/CLOB/Data clients, rate budget, WS book stream w/ gap detection, snapshot recorder, discovery filters; recorded fixtures + `live` contract tests; verify all **[unverified]** API facts | M1 | contract, failure (429/5xx/timeouts/stale), WS reconnect | 24 h recorder run without gaps>freshness; docs updated with verified facts | L | API drift, WS stability |
| M3 | `portfolio` ledger (double-entry), `execution` state machine + idempotency, **paper adapter** (book walk, fees, partial, queue model, expiry), settlement incl. disputes/void/50-50; port upstream scenarios | M2 | simulation, execution (races, dup, partial→cancel), settlement golden, crash-injection | ledger always balances; all dangerous-scenario tests for paper pass | L | fill-model fidelity |
| M4 | `ev`, sizing (Kelly/fixed/caps/correlation), **risk gateway**, breakers, kill switch, policy store | M3 | property tests (no cap breach), breaker clear/trip, golden decisions | risk module has no forbidden imports; orders w/o decision impossible (FK+code) | M | subtle sizing math |
| M5 | `probability`: forecaster interface, baseline + stat models, evidence store/validators, LLM adapter (optional), scoring, calibration | M2 | validator fuzz, scoring math vs reference, walk-forward no-leak test | forecasts immutable; fabricated-evidence test rejected; baseline scored | L | no-edge reality |
| M6 | `strategies` S1–S8 (disabled by default), autonomous loop, FastAPI, React dashboard & pages, mode banner, operator controls, Playwright e2e | M4,M5 | e2e, auth/route isolation, UI paper/live distinction | end-to-end paper day on live data with decisions fully traceable | L | scope creep (UI) |
| M7 | Analytics, backtester (same risk+broker), experiment/version promotion workflow | M6 | stats tests, reproducibility | report with CIs, baselines; promotion gates enforced | M | stats misuse |
| M8 | Hardening: stress, restart/crash drills, Windows soak (≥14 d paper), independent review of financial logic, security tests | M7 | stress, security | no P0/P1 open; reconciliation/ledger clean over soak | M | Windows sleep/reboot |
| M9 | **LIVE** adapter + signer + reconciler + eligibility + heartbeat; mocks first, then operator-supervised minimal real order | M8 + OD-02/05/09 + legal eligibility | mock exchange, signer protocol, reconcile, kill-switch drills | operator sign-off; shadow-vs-real fill comparison documented | L | legal, key custody, API churn |
| M10 | Optional MCP read+propose server | M6 | tool-surface test (no exec tools) | — | S | scope |

## Implementation order within a milestone
Tests/fixtures first → pure logic → persistence → wiring → docs/STATUS update.

## Global risks
Legal eligibility (OD-02) · API/doc drift · no real edge (KL-06) · over-engineering · Windows 10 reliability · key custody. Mitigations in linked docs.
