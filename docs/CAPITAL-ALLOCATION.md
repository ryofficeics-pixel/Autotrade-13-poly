# Capital Allocation

**Bankroll is undecided.** `bankroll_usd` is operator policy ([CONFIGURATION](CONFIGURATION.md)); PAPER defaults to a *virtual* amount the operator can set immediately (placeholder in config examples only; no default is assumed in LIVE — LIVE refuses to start with `bankroll_usd` unset). The AI cannot change it.

## Sizing (binary token bought at all-in cost `c`, conservative win prob `p = p_lo`)
- Kelly fraction of bankroll: `f* = (p − c)/(1 − c)` if `p > c`, else 0.
- Used fraction: `f = k · f*`, **k = 0.25 default** (fractional Kelly), never 1.0 by default; operator can set k ∈ (0, 0.5] (values > 0.5 rejected by config validation).
- Alternative `fixed_fraction` method: `f = fixed_pct`.
- Then apply, in order, the minimum of:
  1. per-market cap (default 5% of bankroll), per-event cap (default 8%), per-category cap, `correlation_group` cap (correlated markets share one cap),
  2. portfolio exposure cap (default 50% deployed; rest is **reserve** ≥ `reserve_pct`),
  3. depth cap: size ≤ `max_book_fraction` of visible depth within `max_slippage`,
  4. strategy `max_position_usd`,
  5. risk gateway's own limits (final authority; may shrink or reject).
- Round down to tick/size increments; below `min_order_usd` or exchange `min_order_size` → no trade.
- **Cash may remain unallocated.** No pressure to deploy.

## Correlation-aware
Positions in the same `correlation_group` are treated as one bet for caps; a basket's Kelly uses `f = k·f*/(1 + (m−1)ρ̄)` approximation (documented heuristic, ρ̄ conservative default 0.5 when unknown). Exposure netting across YES/NO of the same market is computed on net share exposure, not gross.

## Dynamic adjustments
Drawdown scaling: size multiplier steps down at 50% of the drawdown limit (default ×0.5). After consecutive losses (see [RISK-MANAGEMENT](RISK-MANAGEMENT.md)) cooldown. `UNPROVEN` model/strategy → multiplier ≤ 0.25.

## Why conservative p
Kelly is hypersensitive to overestimated edge; using `p_lo` and fractional k bounds ruin risk. With no calibration history the interval is wide and sizes are small by construction.
