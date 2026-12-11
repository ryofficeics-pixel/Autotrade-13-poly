# Data Flow

## Decision loop (identical for PAPER and LIVE up to the adapter)
```mermaid
sequenceDiagram
  participant S as Scheduler
  participant MD as market_data
  participant MI as discovery
  participant P as probability
  participant ST as strategies
  participant EV as ev
  participant R as risk
  participant X as execution
  participant A as adapter (paper|live)
  participant L as ledger
  S->>MD: refresh universe (Gamma) + books (CLOB/WS)
  MD->>MI: snapshots (timestamped, source-tagged)
  MI->>P: ranked candidate markets
  P->>P: forecast (evidence → model → calibrate) → immutable record
  P->>ST: forecasts + snapshots
  ST->>EV: candidate (token, side, limit, p_hat/p_lo)
  EV->>ST: net EV, edge, size suggestion
  ST->>R: Intent (strategy@version, EV breakdown, refs)
  R->>R: deterministic checks vs operator policy
  R-->>X: Decision APPROVED/SHRUNK (id) or REJECTED (reason)
  X->>A: Order(client_order_id, risk_decision_id)
  A-->>X: ack / fills / cancel / unknown
  X->>L: postings (idempotent per fill id)
  L->>R: exposure, P&L, drawdown (read)
```
Every arrow persists a row with refs to its inputs (INV-18), so any trade reconstructs to: snapshot ids → forecast id → strategy version → EV calc → risk decision → order → fills → ledger entries.

## Cadence (defaults, configurable — [CONFIGURATION](CONFIGURATION.md))
| Loop | Default |
|---|---|
| Universe refresh (Gamma, keyset) | 5 min; tag/volume-sorted, filtered |
| Watchlist books | WS for watched tokens; REST fallback 15 s |
| Forecast refresh | on trigger (price move > x, new evidence, reassess condition) — not on a timer for every market |
| Risk/portfolio mark | 10 s |
| Order reconcile (live) | 15 s + after any `Unknown` |
| Settlement scan | 10 min |
| Snapshots to disk | 1/min per watched market, plus on trigger |

## Freshness gates (fail closed)
Entry requires: book age ≤ `book_max_age_s` (default 10), market metadata age ≤ 5 min, no WS gap, clock skew OK. Violation → intent rejected with `STALE_DATA`; paper fills never use a stale book.
