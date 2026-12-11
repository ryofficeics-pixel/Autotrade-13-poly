# Strategy Engine

Strategies are independent, versioned plug-ins. They read forecasts/snapshots and emit **Intents**. They cannot import risk/execution (CI-enforced) and cannot place orders.

## Strategy contract
```
class Strategy(Protocol):
    id: str; version: int; config: StrategyConfig   # frozen after promotion
    def evaluate(ctx: ReadOnlyContext) -> list[Intent]    # entries
    def manage(ctx, position) -> list[Intent]             # exits/reduces
```
Config (each strategy, independently): `enabled`, entry conditions, exit conditions, `min_edge`, `min_liquidity`, `max_position_usd`, own risk sub-limits (tighter-only; the global risk gateway is final), categories, TTR window.
Frozen versions: `config_hash`; changes → new version → backtest → forward paper test → promotion ([PERFORMANCE-ANALYTICS](PERFORMANCE-ANALYTICS.md#promotion-gates)). Each strategy has its own paper sub-account tag so P&L is attributable; no pooled "opaque AI" decision.

## Initial strategies (all start DISABLED; enabled per-strategy by operator)
| ID | Idea | Needs `p_hat`? | Notes |
|---|---|---|---|
| S1 value | buy when `p_lo − all_in_cost ≥ min_edge` | yes | core strategy |
| S2 contrarian | fade extreme short-term moves lacking news evidence | yes | evidence-gated; overreaction tested, not assumed |
| S3 momentum | follow sustained moves with confirming flow | no | high decay risk; tight exits |
| S4 mean reversion | revert after liquidity-driven spikes | no | requires depth to exit |
| S5 news-driven | forecast jump on fresh primary-source evidence before price adjusts | yes | needs latency measurement; paper first |
| S6 arbitrage detection | complementary/neg-risk sum violations net of fees & depth | no | detect → intent only if executable atomically enough; partial-leg risk modeled |
| S7 time-to-resolution | near-certain outcomes priced < 1−costs (annualized yield) | partial | resolution-risk dominates; rules_risk filter mandatory |
| S8 cross-market discrepancy | logically linked markets with inconsistent prices | yes | correlation groups; implication constraints |

## Expected Value Engine
Pure module `ev` (no I/O), used by strategies for proposals and re-run by the risk gateway for verification (no strategy trusted).

Buying outcome token at depth-walked VWAP `a` for `n` shares:
- `fee = Σ_levels shares_i · r · p_i(1−p_i)` (taker, r from market feeSchedule; 0 for maker)
- all-in cost per share `c = a + fee/n`
- **Net EV/share (taker)** `= p_eff − c`, with `p_eff = p_lo` for sizing/gating (`p_hat` shown for information)
- **Maker (resting)**: `EV = q_fill · (p_eff − a_limit) − (1−q_fill)·opportunity_cost`, `q_fill` from conservative queue model (see [PAPER-TRADING](PAPER-TRADING.md)), adverse-selection haircut.
- Selling/closing: `EV_exit = bid_vwap − fee` vs hold value `p_eff` (hold if `p_eff − bid_vwap` exceeds carry cost).
- **Time**: `annualized = (EV/c)·(365/days_to_resolution)`; capital lock-up cost `λ·c·days/365` deducted (λ operator-set hurdle rate).
- **Downside**: max loss = `n·c` (binary, fully collateralized); `P(loss)=1−p_eff`; also resolution-dispute haircut `δ` (default 1% of cost, configurable).
- Output `EVBreakdown` JSON stored on the intent (every term).

**Gate:** intent requires `net_edge = p_lo − c ≥ min_edge` (default 0.03), `spread ≤ max_spread`, `n·... ≥ min_order`, `exec_prob ≥ min_exec_prob`, and `annualized ≥ hurdle`. `p_hat > p_mkt` alone never suffices.

## Evaluation per strategy
Own Brier/log-loss attribution (where applicable), net P&L after fees/slippage, hit rate, EV-realized vs EV-predicted (calibration of the EV engine itself), drawdown, capacity. Strategies with insufficient sample are labeled `UNPROVEN`.
