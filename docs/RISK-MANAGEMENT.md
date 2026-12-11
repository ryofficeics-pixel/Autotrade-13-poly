# Risk Management

Separate, deterministic, independently testable subsystem. **Lives in `autotrade.risk`; imports no strategy/probability/agent code.** Limits live in `policy_versions` (operator-written), not in strategy or prompt files. Every number below is a *proposed* default and is **PROVISIONAL** until the operator approves a policy version (LIVE refuses to start on a PROVISIONAL or unset policy; PAPER may run on defaults marked as such).

## Gateway
`decide(intent, portfolio_view, market_view, policy) -> Decision(APPROVED | SHRUNK(size) | REJECTED(reasons))`. Pure function of its inputs + injected clock. The execution engine rejects any order without an APPROVED/SHRUNK decision id whose parameters match the order. Re-computes EV independently; does not trust the strategy's numbers.

## Limits (all configurable)
| ID | Limit | Proposed default |
|---|---|---|
| RL-01 | Max daily loss (realized + mark-to-market, UTC day) | 5% of day-start equity |
| RL-02 | Max total drawdown from peak equity | 20% |
| RL-03 | Max exposure per market | 5% bankroll |
| RL-04 | Max exposure per event / correlation group | 8% |
| RL-05 | Max portfolio concentration (one category) | 30% of deployed |
| RL-06 | Max total deployed | 50% |
| RL-07 | Max single order size | 2% bankroll |
| RL-08 | Min liquidity (depth within 3¢) | operator; $500 |
| RL-09 | Max spread | 6¢ |
| RL-10 | Min risk-adjusted edge (`p_lo − c`) | 3¢ |
| RL-11 | Max open orders | 20 |
| RL-12 | Max concurrent positions | 15 |
| RL-13 | Max orders/day, max new positions/day | 50 / 10 |
| RL-14 | Consecutive-loss pause | 5 losing *closed positions* → pause |
| RL-15 | Cooldown after unusual loss (single loss > 2× avg or > 1.5% bankroll) | 6 h on that strategy |
| RL-16 | Data freshness (book age, metadata age) | 10 s / 5 min |
| RL-17 | Max slippage vs touch | 2¢ |
| RL-18 | Model/strategy status multiplier (`UNPROVEN` ≤ 0.25) | enforced |
| RL-19 | Min days/hours to resolution; ambiguous-rules exclusion | configurable |
| RL-20 | LLM budget (USD/day) | operator |

Autotrade-12 lesson: a breaker that can never clear is a bug (its consecutive-loss counter could not reset while halted). Here, streaks count from the last operator resume/cooldown expiry; breaker clear conditions are tested ([TESTING](TESTING.md)).

## Hard-limit procedure (breach of RL-01/02/14 or kill switch)
1. Reject all new orders (`TRADING_HALTED`).
2. Cancel outstanding **entry** orders where safe/supported (cancel is always allowed even in cancel-only mode).
3. Preserve all portfolio records; positions are **not** automatically liquidated.
4. Persist reason + metrics (`operator_events`); halt survives restart (INV-17).
5. Show a prominent banner (not a toast stream).
6. Resume requires operator action with a review note (drawdown/invariant/kill switch); some (daily loss) additionally wait for the next UTC day.

## Three independent shutdown policies (operator picks per event class; defaults in config)
| Policy | Effect |
|---|---|
| `HALT_ENTRIES` | block new risk-increasing orders; exits and cancels still allowed (default) |
| `CANCEL_OPEN` | + cancel resting orders |
| `PROTECT_POSITIONS` | + apply exit rules (reduce-only; closing orders allowed); never mass-market-sell by default |
| `LIQUIDATE` | explicit operator command only; never triggered automatically |

## Kill switch
Operator-only (UI button, CLI, and a file flag `data/KILL` the engine polls). The AI has no API to clear or set policy. Kill = `HALT_ENTRIES + CANCEL_OPEN`; LIVE adapter additionally calls cancel-all and stops the heartbeat/signer. Heartbeat auto-cancel (exchange-side dead-man switch, 5 s heartbeat per docs) is used in LIVE so a crashed engine does not leave stale orders **[verify exact endpoint at M9]**.

## Other controls
Exposure uses executable-value marks (bid VWAP for longs), not mid. Stuck/unresolvable positions count at full exposure. Reduce-only mode after drawdown threshold. Reconciliation mismatch → halt LIVE (INV-21). Clock skew > limit → halt.

## Testability
Property-based tests (hypothesis): no sequence of intents can exceed any cap; golden decision fixtures; mutation of policy only via operator path; import-linter proves isolation.
