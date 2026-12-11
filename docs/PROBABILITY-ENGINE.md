# Probability Engine

The most important intellectual component. It must produce probabilities that are **independent of the market price where evidence supports it**, and must show when it has no edge.

## Four distinct quantities (never interchangeable)
| Quantity | Meaning | Source |
|---|---|---|
| **Probability** `p_hat` | Estimated P(outcome) | model |
| **Confidence** | Reliability of `p_hat`: interval `[p_lo, p_hi]` and a calibration-derived score | computed from calibration history + evidence spread — **never LLM self-report** |
| **Evidence quality** | Source reliability × recency × independence × directness | computed from `evidence_docs` metadata |
| **Expected value** | Net profit per share at an executable price | [ev module](STRATEGY-ENGINE.md#expected-value-engine), uses `p_lo` |

## Forecast record
Immutable row in `forecasts` (+ `evidence_refs`):
market/condition id · token & outcome · `p_hat` · `p_lo`/`p_hi` · `p_mkt` (mid and executable ask/bid at forecast time) · estimated edge · confidence value **and method** · evidence quality · evidence list (url, retrieval time, sha256, document timestamp, source class, reliability, direction) · model id + version + prompt hash · forecast timestamp · `valid_until` · reassessment conditions (price move > x, new document from watched source, T-minus checkpoints).
Written **before** the outcome is known; scoring only ever appends `forecast_scores`. A new view of the same market is a *new* forecast.

## Forecaster interface (provider independent)
```
Forecaster.forecast(market, snapshot, evidence_bundle) -> RawForecast  # pydantic schema
```
Implementations: (1) `MarketBaseline` — p_hat = executable mid, used as the benchmark and fallback; (2) `StatModel` — structured models per category (e.g., crypto threshold markets via lognormal/vol models, economic data via nowcast, sports via Elo/odds-implied if a reliable external line exists); (3) `LLMForecaster` — optional external model returning schema-validated JSON; (4) `Ensemble` — weighted by recent calibrated skill, shrunk toward the market.

## Anti-fabrication controls
1. **Evidence is fetched by our code, not asserted by the model.** The LLM receives documents (with ids); it may cite only provided ids and quote spans that must appear verbatim in the stored text (validator checks substring).
2. Schema validation + contradiction check (e.g., p outside [0,1], interval not containing p, direction inconsistent with cited text) → reject; nothing stored.
3. The LLM's stated confidence is stored as `llm_self_reported` and **ignored** for sizing. Operative confidence = calibration-based (see below) or, when history is insufficient, a conservative prior (wide interval) with `confidence_method="prior"`.
4. Evidence staleness: documents older than `evidence_max_age` for the category are down-weighted/dropped; the market's own price history is flagged as non-independent evidence.
5. Prompt-injection hygiene: fetched text is data in a delimited block; model has no tools that act; output only parsed fields.
6. Deterministic replay: store prompt, model params, response hash.

## Calibration and scoring
- Metrics: Brier, log loss, calibration curve (reliability diagram, ≥10 bins or isotonic), sharpness, **against baselines**: market mid at forecast time, 0.5, base rate per category.
- Skill = baseline_logloss − model_logloss, with bootstrap CI over *markets* (not trades; correlated markets clustered by event).
- Calibrator: isotonic (PAV, implemented in ~40 lines) or Platt, fit only on resolved forecasts, **walk-forward** (never on data after the forecast), minimum N per category (default 50 resolved) before it modifies outputs; before that, outputs are shrunk toward market: `p_adj = w·p_hat + (1−w)·p_mkt` with `w` small (default 0.3) and operator-tunable.
- Interval width: from model disagreement + calibration residuals; floor `min_interval_halfwidth` (default 0.05).
- Reported per model_version, category, probability bucket, liquidity bucket ([PERFORMANCE-ANALYTICS](PERFORMANCE-ANALYTICS.md)).

## When there is no edge
If skill CI includes 0 (or sample too small), the engine labels the model `UNPROVEN`; strategies relying on `p_hat` may only run in PAPER with reduced size, and the UI shows "no demonstrated edge". Strategies not depending on `p_hat` (e.g., arbitrage detection) are unaffected.

## Reassessment
Event-driven: triggers in `reassess_conditions`; plus mandatory refresh before any exit decision based on probability and at T-24h/T-1h for open positions.

## Cost control
Forecast only markets passing [MARKET-INTELLIGENCE](MARKET-INTELLIGENCE.md) filters and with prefilter edge potential; per-day LLM token/USD budget (operator-set, hard stop).
