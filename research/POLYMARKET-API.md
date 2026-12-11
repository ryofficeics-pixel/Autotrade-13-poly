# Polymarket API Research Notes

Source: official docs (docs.polymarket.com) read 2026-12-11 by a fetch agent; pages used: `llms.txt`, `api-reference/{rate-limits,trading-rate-limits,geoblock,wss/market,data-api/overview}`, `trading/{fees,wallets-auth,place-orders}`, `concepts/{pusd,resolution}`, `getting-started/sdks-apis`, `changelog/sdks`, `migrate/clob-sdk-to-unified-sdk`. Truncated pages were summarized by the tool → `[summary]`. Cross-checked against upstream's wire-probed facts ([UPSTREAM-AUDIT](../docs/UPSTREAM-AUDIT.md#verified-wire-facts)). **Everything here is to be re-verified by contract tests (M2) and at M9.**

## Hosts
CLOB `clob.polymarket.com` · Gamma `gamma-api.polymarket.com` · Data `data-api.polymarket.com` (v2 `/v2/*`, cursor-only pagination, no auth) · Market WS `wss://ws-subscriptions-clob.polymarket.com/ws/market` · Geoblock `polymarket.com/api/geoblock` · Chain Polygon 137.

## Auth (CLOB)
L1: EIP-712 `ClobAuth` (domain `ClobAuthDomain` v1, chain 137) → `POST /auth/api-key` or `GET /auth/derive-api-key` → `apiKey, secret, passphrase`. L2 headers: `POLY_ADDRESS, POLY_SIGNATURE, POLY_TIMESTAMP, POLY_API_KEY, POLY_PASSPHRASE`; signature = HMAC-SHA256(base64-decoded secret, timestamp+METHOD+path+body), urlsafe base64.

## Wallet/signature types
0 EOA · 1 POLY_PROXY · 2 GNOSIS_SAFE · 3 Deposit Wallet (default for accounts created on/after 2026-05-04; ERC-7739-wrapped signature). Session keys: scoped signer up to 180 days (SDK 0.8.1).

## Orders
`POST /order` body `{deferExec, order, orderType, owner, postOnly?}`; batch `POST /orders` ≤ 15. Order struct: salt, maker, signer, tokenId, makerAmount, takerAmount, side(0 buy/1 sell), signatureType, timestamp(ms), metadata, builder; amounts 6-dp ints; domain "Polymarket CTF Exchange" version "3" (V2) / "2" (CTF). Types: GTC, GTD (≥3 min out; expires 60 s early), FOK, FAK (SDK market default), post-only. Market BUY amount is pre-fee; fees added on top unless `maxSpend`. Response status `live|matched|delayed|unmatched`. Cancel: `DELETE /order`, `/orders` (≤1000), `/cancel-all`, `/cancel-market-orders`. Heartbeat: every 5 s; stops ⇒ open orders auto-cancel (exact path **unverified**). `min_order_size` per market in `/book`; tick sizes 0.1…0.0001 per market.

## Rate limits (per 10 s unless noted; Cloudflare throttles)
General 15,000 · Gamma `/markets` 300, `/events` 500, general 4,000 · Data v2 general 800, trades 300, positions 200, prices-history 200 · CLOB general 9,000, `/book` 1500, `/books` 500, `/price(s)` 1500/500, `/midpoint(s)` 1500/500 · trading: `POST /order` 5000/10 s & 120k/10 min, `DELETE /order` same, `POST /orders` 2000/21k, cancel-all 250/6k. Per-signer token buckets (Standard: order 40/s burst 60; cancel 80/s burst 120; higher tiers by 30-day maker volume). Headers `Poly-RateLimit-*`, `Retry-After`. Enforcement status after July-2026 warning mode **unverified**.

## Fees
`fee = C × feeRate × p × (1−p)`, taker only, 5 dp, min 0.00001; makers 0 (+ rebates). Rates by category in docs (e.g., sports/finance/tech/politics-elections 0.05; crypto other, economics, culture, weather, mentions, politics-other 0.01; geopolitics 0). Deprecated: fee-rate endpoints and WS `fee_rate_bps`. Use Gamma `feesEnabled`/`feeSchedule`.

## Collateral
pUSD (ERC-20, 6 dp, 1:1 USDC-backed) is trading collateral; onramp wraps USDC.e; approvals needed for exchanges (V2, standard, neg-risk, neg-risk adapter) and CTF `setApprovalForAll`. Contract addresses listed in docs (`resources/contracts.md` — re-read before M9; do not copy from here).

## Resolution
UMA Optimistic Oracle: proposal, ~2 h challenge window; dispute → 24–48 h debate + ~48 h vote (disputed total 4–6 days); 50/50 → tokens redeem at $0.50; Chainlink TWAP for Up/Down markets; redeem winners at $1 via SDK `redeemPositions`.

## Geoblock
`GET polymarket.com/api/geoblock` → `blocked, ip, country, region`. Three tiers: fully blocked (IR, SY, CU, KP, Crimea/Donetsk/Luhansk), close-only on UI **and API** (long list incl. US, GB, FR, DE, IT, PL, SG, AU, BE, … — re-read), close-only on UI only (IE, JP, MT-sports, NL, KR). Orders from blocked regions rejected.

## SDKs
Unified: `polymarket-client` (PyPI; sync+async; docs list 0.22.0), `@polymarket/client` (npm). Legacy: `py-clob-client-v2` etc. License of SDKs unverified.

## Recent changes noted
Data API v1→v2; `GET /data/orders` with `asset_id` needs `market` (400 from 2026-12-14 per changelog); RTDS removed in favour of PolyBolt topics; book hash → sequence.

## Gaps
Gamma endpoint paths/shapes (use upstream-probed + fresh probes) · heartbeat path · user WS auth/subscription · general min order size rule · tick-size endpoint path · licenses · enforcement of trading limits · full FOK/FAK/GTD semantics.
