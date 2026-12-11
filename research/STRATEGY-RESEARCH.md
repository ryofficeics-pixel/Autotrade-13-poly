# Strategy Research

Hypotheses are **claims to test**, not facts.
| Strategy | Hypothesis | What would falsify it | Main cost/risk |
|---|---|---|---|
| Value | calibrated p_lo exceeds executable cost often enough | skill CI includes 0; realized EV < predicted | model error; fees |
| Contrarian | sharp moves w/o evidence mean-revert | returns after spikes ≈ 0 net of spread | thin books, informed flow |
| Momentum | slow information diffusion → drift | no drift beyond spread | decay, adverse selection |
| Mean reversion | liquidity shocks revert | reversion < spread | trapped in illiquid exit |
| News-driven | we update before price | measured lag ≤ 0 | latency, false positives |
| Arbitrage | complement/neg-risk sums violated net of fees | opportunities vanish after fees/depth | leg risk, small size |
| Time-to-resolution | near-certain outcomes underpriced vs lock-up | resolution surprises exceed discount | rule ambiguity, disputes |
| Cross-market | logically linked markets inconsistent | gaps close without our trade being profitable | correlation, resolution wording differences |

Each is implemented disabled, evaluated independently ([PERFORMANCE-ANALYTICS](../docs/PERFORMANCE-ANALYTICS.md)), with its own version history. Expect most to fail; recording failures is a deliverable.
