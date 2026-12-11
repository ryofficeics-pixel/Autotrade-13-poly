# Market Intelligence

## Pipeline
1. **Universe**: Gamma keyset pagination over active markets; tag → category mapping (politics, crypto, economics, tech, AI, sports, global events, business, science, other). Cache metadata 5 min.
2. **Quality pre-filter** (cheap, no order book): active & accepting orders, not closed, volume24h ≥ `min_volume_24h`, liquidity ≥ `min_liquidity`, end date within `[min_ttr, max_ttr]`, category allow-list. Failing markets are not scanned further (budget protection).
3. **Book check** (REST, then WS for survivors): spread ≤ `max_spread`, depth within X¢ of touch ≥ `min_depth_usd`, tick size/min order known.
4. **Scoring**: `opportunity_score` = f(liquidity, spread, volume, time-to-resolution, |p_hat − p_mkt| once forecast exists, strategy-specific signals). Documented, versioned, deterministic.
5. **Watchlist** (bounded N, default 200) gets WS subscriptions and snapshots.

## Signals
| Signal | Method |
|---|---|
| Unusual activity | z-score of volume/trade count vs trailing window; large one-sided book change; price jump with thin follow-through |
| Mispricing candidates | forecast vs executable price net of costs (not mid) |
| Complementary-sum arbitrage | `ask_yes + ask_no < 1 − fees` (rare; must survive fees and depth) |
| Neg-risk event consistency | Σ outcome prices vs 1 within a mutually exclusive event; flag, never auto-trade without strategy v-gate |
| Correlated markets | same event, shared entity/keywords, historical co-movement; produces `correlation_group` ids used by [CAPITAL-ALLOCATION](CAPITAL-ALLOCATION.md) |
| Resolution calendar | upcoming end dates; resolution-risk flags (ambiguous rules, UMA dispute history) |

## Resolution-risk
Each market gets a `rules_risk` note derived from its description (ambiguity, source of truth, edge cases). Ambiguous-rule markets are excluded by default; operator can allow.

## Outputs
`scanner_scores`, `correlation_groups`, ranked opportunity list (API + dashboard). All filters in [CONFIGURATION](CONFIGURATION.md).
