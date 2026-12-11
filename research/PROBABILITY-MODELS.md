# Probability Model Research

## Baselines (always computed)
Market mid; executable mid; 0.5; category base rate. A model is "skilled" only if it beats the market baseline on log loss out-of-sample (cluster-bootstrap CI > 0).

## Candidate approaches
| Approach | Where it can help | Caveats |
|---|---|---|
| Market-implied de-biasing (favourite–longshot adjustment) | long-shot markets often overpriced in literature; fit on our recorded data | must be verified on Polymarket data; fees eat small effects |
| Crypto threshold/range markets | lognormal with implied/realized vol from public price feeds | needs a price source; jump risk; time-decay |
| Economic releases | nowcast/consensus vs threshold | consensus source reliability |
| Sports | external odds-implied probabilities (de-vigged) | needs licensed/available odds; often already efficient |
| Politics/news | LLM over fetched primary documents + poll aggregates | highest fabrication/leakage risk; heavy shrinkage |
| Ensembles | weight by walk-forward skill | overfit risk with few resolved markets |

## Scoring
Brier, log loss, reliability curve, ECE (reported with bin CIs), sharpness; compare vs baseline; cluster bootstrap by event; require pre-registered evaluation windows. Isotonic/Platt calibration walk-forward only; minimum resolved sample before applying.

## LLM-specific
Stored prompts + response hashes; temperature fixed; self-reported confidence logged but unused; evidence-quote substring validation; leakage control: only forward (pre-resolution) scoring counts as evidence.

Literature pointers (verify before citing): Tetlock-style forecasting calibration; favourite–longshot bias in betting markets; Kelly criterion estimation-error literature.
