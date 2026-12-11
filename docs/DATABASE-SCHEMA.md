# Database Schema (design)

SQLite, WAL, `PRAGMA foreign_keys=ON`, `busy_timeout`, one writer. Migrations are numbered SQL files (`migrations/0001_*.sql`), applied in a transaction after an automatic file backup; `schema_version` table. Financial and audit tables are **append-only** (triggers reject UPDATE/DELETE; corrections are reversing entries). Money: INTEGER micro-units (1 USD = 1_000_000); shares: INTEGER micro-shares; probabilities: REAL (not money). Timestamps: INTEGER epoch-ms UTC.

Two DB files: `core.db` (ledger, orders, policy, audit — precious) and `market.db` (snapshots/cache — rebuildable, prunable). Rationale: retention never touches financial data (INV-20).

```mermaid
erDiagram
  accounts ||--o{ ledger_entries : has
  accounts ||--o{ orders : places
  markets ||--o{ tokens : has
  tokens ||--o{ forecasts : forecast_for
  forecasts ||--o{ evidence_refs : cites
  evidence_docs ||--o{ evidence_refs : used_by
  strategy_versions ||--o{ intents : emits
  forecasts ||--o{ intents : informs
  intents ||--|| risk_decisions : judged_by
  risk_decisions ||--o| orders : authorizes
  orders ||--o{ fills : produces
  fills ||--o{ ledger_entries : posts
  orders ||--o{ order_events : logs
  policy_versions ||--o{ risk_decisions : applied
```

## core.db tables
| Table | Key columns / notes |
|---|---|
| `schema_version` | version, applied_at |
| `accounts` | id, mode (`PAPER`/`LIVE`), name, currency=`USD`, created_at. Separate account per mode; never merged |
| `ledger_entries` | id, account_id, txn_id, fill_id?, kind (deposit, buy, sell, fee, rebate, settlement, adjustment), debit_acct, credit_acct, amount_micro, ts. Double-entry: sum per txn = 0. Append-only |
| `positions_view` | derived (view), not stored truth; plus `position_snapshots` per day |
| `policy_versions` | id, hash, body JSON (limits, bankroll, mode flags), created_by=`operator`, activated_at. Immutable; AI has no write path |
| `operator_events` | policy changes, live activation, kill switch, breaker resumes, with typed-confirm text hash |
| `strategy_versions` | id, name, version, config JSON, config_hash, state (RESEARCH/BACKTESTED/CANDIDATE_PAPER/ACTIVE/RETIRED), frozen_at |
| `model_versions` | id, name, version, provider, params hash, prompt hash |
| `forecasts` | id, token_id, p_hat, p_lo, p_hi, p_mkt_at_forecast, confidence_method, confidence, evidence_quality, edge_est, model_version_id, forecast_ts, valid_until, reassess_conditions JSON, status. **Immutable** |
| `evidence_docs` | id, url, retrieved_at, content_sha256, source_class, reliability_score, stored_path |
| `evidence_refs` | forecast_id, doc_id, quote_span, direction, doc_timestamp |
| `intents` | id, strategy_version_id, forecast_id, token_id, side, limit_px, size_micro_sh, ev_breakdown JSON, snapshot_id, ts |
| `risk_decisions` | id, intent_id (unique), policy_version_id, verdict, approved_size, reasons JSON, ts |
| `orders` | id, account_id, risk_decision_id **NOT NULL FK**, client_order_id UNIQUE, exchange_order_id?, token_id, side, type, tif, limit_px, size, state, created/updated |
| `order_events` | order_id, seq, event, payload, ts (append-only) |
| `fills` | id, order_id, exch_trade_id? UNIQUE, px, size, fee_micro, liquidity (maker/taker), ts, source (`paper_sim`/`exchange`) |
| `resolutions` | condition_id, resolved_at, winning_outcome, uma_status, source_payload, applied_txn_id UNIQUE |
| `forecast_scores` | forecast_id, outcome, brier, logloss, baseline_brier, baseline_logloss, scored_at |
| `experiments` | id, hypothesis, baseline_version, candidate_version, preregistered_criteria JSON, status, result JSON |
| `audit_log` | id, ts, actor (`operator`/`system`/`agent:<id>`), action, ref, payload (append-only; optional hash chain) |
| `reconciliations` | id, ts, kind, expected, observed, diff, resolved_by |

## market.db tables
`markets`, `events`, `tokens`, `book_snapshots` (token_id, ts, bids/asks JSON compressed, seq/hash), `price_points`, `market_stats` (volume, liquidity, spread), `api_cache`, `scanner_scores`. Retention: raw books 14 d, then downsampled to 1/h; price points kept. Never prune anything referenced by `intents.snapshot_id` (copied to `core.db` as `decision_snapshots`).

## Invariants enforced in SQL
- `orders.risk_decision_id` NOT NULL FK; `risk_decisions.intent_id` UNIQUE.
- `fills.exch_trade_id` UNIQUE (duplicate fill post impossible); `resolutions.applied_txn_id` UNIQUE.
- Triggers: no UPDATE/DELETE on append-only tables; ledger txn sums to 0 (checked at COMMIT by a verifier job and in tests).
- Cash ≥ 0 check per account at post time (INV-12).
