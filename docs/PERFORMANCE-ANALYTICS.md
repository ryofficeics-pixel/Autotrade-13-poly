# Performance Analytics and Learning

## Metrics (per mode, account, strategy, category, probability bucket, liquidity bucket, model version)
Total/realized/unrealized P&L (net of fees) · ROI on capital-at-risk and on bankroll · win rate · avg return/trade · realized EV vs predicted EV · Brier · log loss · calibration curve · max drawdown (equity, mark-to-market on bid VWAP) · profit factor · avg holding time · turnover · Sharpe/Sortino **only when ≥ 60 daily observations and returns not dominated by one position** (else shown as "n/a — insufficient data") · exposure stats · fill quality (slippage vs touch, maker/taker mix, fill ratio) · rejected-by-risk counts.

Paper and live are reported separately, never aggregated.

## Statistical honesty
- Unit of analysis = independent *markets/events*, not trades; cluster bootstrap by event for CIs.
- Always show N, CI, and baseline comparison (market-price forecast; buy-and-hold-at-ask for P&L benchmark; random-entry same-cost control).
- Multiple-testing: number of strategies/versions tried is recorded; promotion thresholds are pre-registered per experiment (look-ahead and p-hacking guard).
- Survivorship/look-ahead: backtests use point-in-time snapshots recorded by us; Polymarket historical prices from Data API v2 only for coarse research, labelled as such (no historical depth → fill model is approximate).
- **No profitability claim without**: ≥ `min_resolved` (default 200 independent resolved markets, ≥ 90 days), positive net EV with CI lower bound > 0 on a pre-registered strategy version, skill vs baseline CI > 0, calibration reasonable, no drift in fill-model bias.

## Controlled experiments & version promotion
Every strategy/model change = new immutable version with: number, reason, evidence links, backtest report, forward paper-test report (shadow, same data), baseline comparison, **pre-registered promotion criteria**. The learning loop may *propose* (agents write `experiments` rows in RESEARCH state); it never silently modifies a running version.

### Promotion gates
| From → To | Criteria (defaults, operator-editable via policy; PROVISIONAL) |
|---|---|
| RESEARCH → BACKTESTED | reproducible report; fixed data window; fees/slippage modeled |
| BACKTESTED → CANDIDATE_PAPER | beats baseline in-sample *and* held-out period; no risk-limit breaches in sim |
| CANDIDATE_PAPER → ACTIVE (PAPER) | ≥ 30 days and ≥ 100 independent trades/markets forward; net EV CI lower bound ≥ 0; max DD within policy; operator approval |
| ACTIVE(PAPER) → eligible LIVE | ≥ 90 days paper, evidence gate above, fidelity check, reconciliation clean, operator approval + explicit live activation |
Operator approval is an authenticated human action; agents cannot call it.

## Audit
Any trade is reconstructable from `audit_log` + refs ([DATA-FLOW](DATA-FLOW.md)). Reports exportable to CSV/JSON under `data/exports/`.
