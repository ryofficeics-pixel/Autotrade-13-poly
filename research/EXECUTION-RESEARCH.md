# Execution Research

## Paper fidelity
- Taker fills: walking the displayed book is accurate to the extent the snapshot is fresh and nobody else trades in the latency window. Mitigate with simulated latency + fresh re-fetch.
- Maker fills: the dominant error source. Displayed queue is unknowable exactly; we model `queue_ahead` and require trade-through events. Adverse selection (fills happen when price moves against you) is reported via post-fill drift.
- Binary-market specifics: buying YES at a and NO at b with a+b<1−fees is an arbitrage, but legs are separate orders (leg risk); neg-risk events enable conversion — not modelled until a strategy needs it.

## Live execution design notes
- Prefer marketable-limit FAK with an explicit price cap over market orders; GTC post-only for patient entries (maker fee 0, possible rebates).
- Idempotency: persist intent → order id before send; reconcile unknown by open-orders + trades queries.
- Latency/colocation: irrelevant to our strategy class; no eu-west-2 colocation.
- Fees dominate near 50¢ at 5% category rates (max fee/share = 0.05 × 0.25 = 1.25¢ at p=0.5): a 3¢ min edge default is intentionally above this.
- Settlement/redemption and disputes tie capital up days; included in EV (hurdle rate, δ).

## Open research items
Measure real WS vs REST latency (M2) · estimate queue depletion rates from recorded trades (M3) · shadow-vs-real fill bias (M9).
