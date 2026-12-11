# Live Execution

**Status: not implemented; disabled by default; built last (M9).** Paper must remain fully functional if LIVE is unavailable or prohibited.

## Eligibility — never assume API connectivity means trading is permitted
Activation preconditions (all required, re-checked on a schedule and before each session start):
1. Operator has set `bankroll_usd`, approved a non-PROVISIONAL policy, and performed the typed-confirmation activation.
2. **Geoblock check** `GET https://polymarket.com/api/geoblock` returns `blocked=false` *and* the returned country/region is not in a close-only/blocked list that forbids opening positions (docs list e.g. close-only on frontend+API for many countries including US, GB, FR, DE, SG, AU…, and full blocks for IR, SY, CU, KP, Crimea/Donetsk/Luhansk — list **must be re-read at M9**, it changes). If close-only: LIVE enters `REDUCE_ONLY`. If blocked: LIVE refuses.
3. Operator attests (recorded) they are legally permitted to trade and the account is in good standing. The system does not verify legality and never uses VPN/proxy logic or evasion.
4. Wallet/credentials provisioned in OS secret store; signer self-test passes; reconciliation clean; heartbeat/cancel path tested against the real API with a **minimal-size** order under operator watch.
Operator jurisdiction is **unknown** to this project (insufficient data) — the geoblock endpoint is the authority.

## Architecture
```mermaid
flowchart LR
  EX[execution engine] -->|Order + risk_decision_id| LA[live adapter]
  LA -->|validated OrderSpec only| SG[signer process]
  SG -->|signed order| LA
  LA -->|POST /order| CLOB
  SG --- KS[(Credential Manager)]
  CLOB -->|user WS / REST poll| LA
  LA --> REC[reconciler]
```
- **Signer** is a separate OS process, only reachable via localhost named pipe/loopback with a per-session secret. It exposes exactly: `sign_order(OrderSpec)`, `sign_cancel`, `derive_api_creds`. It re-validates against policy snapshot: market allow-list, price ∈ [tick, 1−tick], size ≤ RL-07, notional ≤ remaining daily budget, side/limit sanity, `risk_decision_id` signature (HMAC by risk module key), nonce uniqueness. It cannot sign transfers/approvals except a fixed pre-approved set performed by an operator CLI command, never by the AI path.
- AI/agent code has **no** import path to the signer or key material.
- Market-data code has no credentials; wallet credentials never reach logs.

## Order handling
- `client_order_id` (UUID) persisted **before** submission; local unique constraint = duplicate-request prevention. Exchange has no documented client id idempotency **[verify]**, so dedupe is by our id + matching open orders by (token, side, price, size, salt/timestamp).
- Network failure/timeout after send → state `Unknown` → reconcile via open orders / trades; no resubmission until resolved; market locked for new orders meanwhile.
- Default tactic: post-only or marketable-limit FAK with price cap; never unbounded market orders. Market BUY amounts exclude fee — size accordingly.
- Exchange-side dead-man: periodic heartbeat enabling auto-cancel on loss of engine **[verify]**.
- Rate budgeting per documented limits (per-signer buckets; 429 → `Retry-After`).
- Fills come from user WS + REST truth; ledger posts keyed by `exch_trade_id` (unique).
- Allowances/approvals: one-time, operator-run setup CLI (pUSD for exchanges, CTF approvals incl. neg-risk adapter) — never automatic from the AI path.

## Reconciliation
Every 15 s and on start: compare local open orders, positions, balances vs CLOB open orders, Data API positions, on-chain pUSD balance. Differences → `reconciliations` row; tolerance 0 for orders/positions; any unexplained diff ⇒ `HALT_ENTRIES`, alert, require operator review.

## Settlement
Detect resolved (Gamma `closed` + `umaResolutionStatus=resolved`; WS `market_resolved` optional). Redeem winning tokens via SDK `redeemPositions` (operator-enabled `auto_redeem`; requires signer capability limited to redeem). Dispute path: 4–6 days per docs; positions stay `AWAITING_RESOLUTION`; exposure counted fully.

## Never
Bypass geo/account restrictions · store keys in repo/config/db · let strategies/LLMs reach signer · auto-raise limits · trade with PROVISIONAL policy · use live accounts for ordinary tests.

## Dev/test of LIVE code
Mock CLOB server fixtures (recorded shapes), contract tests against docs, and a testnet is **not** assumed to exist **[unverified]**. First real-money exercise is the operator-supervised minimal order in M9; see [ROADMAP](ROADMAP.md).
