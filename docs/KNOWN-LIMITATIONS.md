# Known Limitations and Honest Caveats

Maintained as the project evolves. Phase 0 entries:

| ID | Limitation | Impact | Mitigation |
|---|---|---|---|
| KL-01 | No code exists; all feasibility claims are design assertions | Latency, memory, WS stability, Windows behaviour untested | Spikes in M1–M3 before dependent design is relied on |
| KL-02 | Polymarket docs read via a fetch agent; several pages truncated/summarized; some facts marked **[unverified]** | Wrong constants (rate tiers, endpoints, order fields) | Contract tests + live probes in M2; re-read docs at M9; wire beats docs |
| KL-03 | Upstream issues/PRs not inspected (GitHub access denied for that repo) | Unknown open bugs | Treat as "insufficient data"; rely on code + tests |
| KL-04 | Operator jurisdiction unknown | LIVE may be prohibited (many jurisdictions are close-only per docs) | Geoblock check + operator attestation; PAPER unaffected |
| KL-05 | Docs-phase review is by the authoring agent (not independent) | Blind spots | Operator review; independent review required before M9 |
| KL-06 | Prediction markets are fairly efficient; base rate of demonstrable retail edge is low | Likely "no edge" result | Engine reports UNPROVEN honestly; baselines mandatory |
| KL-07 | Paper fills ≠ real fills (queue, latency, impact, adverse selection) | Optimistic paper P&L | Pessimistic defaults; shadow-vs-real calibration in M9 |
| KL-08 | Historical order-book depth is not available from the API | Backtests use coarse prices only | Record our own snapshots from day one (M2); labelled limits on backtests |
| KL-09 | LLM forecasts: leakage of outcomes in training data for past events | Inflated backtests | Only score forecasts made *before* resolution on live data; no historical LLM backtests treated as evidence |
| KL-10 | Resolution risk (ambiguous rules, UMA disputes 4–6 days, 50/50 outcomes) | Capital lock-up, losses unrelated to forecast skill | rules_risk filter; dispute haircut δ |
| KL-11 | Fee/rebate programs and rate limits change | Costs/EV shift | Read per market; re-verify at milestones |
| KL-12 | SQLite single writer; localhost only | Fine for scale; no HA | By design; revisit on documented need |
| KL-13 | Caveman/Ponytail philosophies named in the brief could not be identified from available sources | Not applied by name | Interpreted generically as "simple, disciplined"; operator may point to references |
| KL-14 | Windows 10 reaches end of support; Python/Node versions must stay supported on it | Dependency pinning risk | Pin Python 3.12 |
