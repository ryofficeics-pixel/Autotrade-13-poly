# Polymarket API Integration

Authoritative source: official docs (<https://docs.polymarket.com>). Facts below were read 2026-12-11 via a fetch agent; items marked **[unverified]** must be confirmed against the live API/docs at the milestone that first uses them (M2 for read APIs, M9 for trading). Full detail: [research/POLYMARKET-API.md](../research/POLYMARKET-API.md). The upstream project's wire-level findings ([UPSTREAM-AUDIT](UPSTREAM-AUDIT.md#verified-wire-facts)) are an additional, independent source — *when docs and wire disagree, the wire wins and we record it*.

| API | Base | Auth | Use |
|---|---|---|---|
| Gamma | `https://gamma-api.polymarket.com` | none | markets, events, tags, search, metadata, fee flags |
| CLOB (public) | `https://clob.polymarket.com` | none | `/book`, `/price`, `/midpoint`, tick size |
| CLOB (private) | same | L1 EIP-712 → API key; L2 HMAC headers | orders, cancels, balances, open orders, trades |
| Data API | `https://data-api.polymarket.com` (v2 under `/v2`) | none | positions, trades, activity, price history, resolutions |
| Market WS | `wss://ws-subscriptions-clob.polymarket.com/ws/market` | none | live books for subscribed `assets_ids`; send `PING` every 10 s |
| User WS | docs `/api-reference/wss/user` **[unverified]** | API creds | own order/fill events (LIVE) |
| Geoblock | `https://polymarket.com/api/geoblock` | none | `{blocked, ip, country, region}` — website host, not API host |

## Design rules
- **Read-only market data credentials = none.** Wallet/API-key credentials live only in the signer/live adapter ([SECURITY](SECURITY.md)).
- Client-side rate budget below documented limits (CLOB `/book` 1500/10 s, Gamma `/markets` 300/10 s, Data v2 800/10 s general). Cloudflare *throttles* (delays) before rejecting; budget anyway. Trading: per-signer token buckets (Standard tier: 40 order tokens/s, burst 60; cancel 80/s, burst 120) — enforcement status **[unverified]**.
- Parse defensively: Gamma sends booleans as strings; `/midpoint` returns `{"mid": ...}`; resolution has no winner field — see upstream facts.
- Fees: use each market's `feeSchedule`/`feesEnabled`; **never** the deprecated `/fee-rate` endpoints (docs say they return 1000 or 0 and are not the charged rate). Taker fee = `shares × rate × p × (1−p)`, rounded to 5 dp; makers pay 0 (rebate program exists). Category rates in docs range 0–5%; read per market, don't hardcode.
- Collateral is **pUSD** (ERC-20 on Polygon, 6 dp, 1:1 USDC-backed). "USD" in our books = pUSD.
- Order types: GTC, GTD (≥ 3 min out, expires ~60 s early), FOK, FAK, post-only on GTC/GTD. Tick size per market; prices off-grid rejected. `min_order_size` per market from `/book`.
- Official SDK: docs point to unified `polymarket-client` (Python, v0.22.0 per docs **[license unverified]**); older `py-clob-client-v2` is "legacy". Protocol V2 exchange domain version "3"; Deposit Wallet signature type 3 default for accounts from 2026-05-04. LIVE adapter wraps the official SDK inside the signer; we do not hand-roll EIP-712 unless the SDK is unsuitable (ADR-009).
- WebSocket: reconnect with resubscribe, sequence/gap detection → on gap, REST re-snapshot and mark book stale until fresh.
- Docs churn: pin SDK version, run weekly contract tests (marked `live`, outside the default gate) that assert parser shapes and fee-curve equality against the wire.
