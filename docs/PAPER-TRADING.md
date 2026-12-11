# Paper Trading

Real Polymarket data, simulated execution, behind the same `BrokerPort` as LIVE. Upstream's order-book walker is the starting point ([UPSTREAM-AUDIT](UPSTREAM-AUDIT.md)); we rewrite the ledger/limit-order parts.

## Simulation model (every assumption configurable and logged with each fill)
| Aspect | Model | Config |
|---|---|---|
| Marketable orders | Walk the opposite side level by level; FOK all-or-nothing, FAK partial | `book_max_age_s` |
| Fees | taker `shares·rate·p(1−p)` per matched level, 5 dp; maker 0 | from market feeSchedule |
| Spread/slippage | implicit in walk; reported vs best quote and vs mid | — |
| Latency | fill uses book from `t + latency_ms` (fetch fresh snapshot after simulated delay; adverse-move option) | `sim_latency_ms` (default 500) |
| Resting limit orders | **no instant fill when price merely touches.** Queue model: joins behind displayed size at that level (`queue_ahead = level_size × queue_pessimism`, default 1.0); fills only as observed *trades through that price* (WS `last_trade_price`/book deltas) consume the queue; price-through fills allowed | `queue_pessimism`, `fill_on_touch=false` |
| Adverse selection | filled makers incur a configurable post-fill price drift haircut in analytics (reported, not hidden) | `adverse_drift_bps` |
| Partial fills | supported; remainder rests or is cancelled per TIF | — |
| Expiration | GTD expires `60 s` early like the exchange | — |
| Insufficient liquidity | FOK rejects; FAK fills what exists; below min size → reject | — |
| Insufficient balance | cash reservation for open buys (upstream pattern kept); atomic check under write lock | — |
| Matching delay markets | honour `secondsDelay`, order sits `delayed` | — |
| Cancels | race-aware: cancel after a fill leaves the fill | `sim_cancel_latency_ms` |
| Resolution | pay 1/0 only when resolved per [ARCHITECTURE](ARCHITECTURE.md#lifecycles); disputes delay payout | — |
| Min size/tick | enforced from market data, as exchange would | — |

## Accounting
Same double-entry ledger as LIVE, account `mode=PAPER`. Virtual deposit is a ledger entry (`kind=deposit`, source `virtual`). Per-strategy tags on orders → attributable P&L.

## Fidelity honesty
- Known biases: no market impact on other participants; queue model approximate; simulated latency not measured; no rate-limit failures; no on-chain settlement delay.
- Fidelity tests (weekly, `live` marker): simulated fills must lie inside the quoted band; fee equals official curve (upstream's practice, kept).
- "Shadow-vs-real" calibration (LIVE phase): small real orders compared to simulated fills to estimate bias; results documented in [KNOWN-LIMITATIONS](KNOWN-LIMITATIONS.md).
- Paper P&L is *never* summed with live P&L and never labelled "profit" without the [evidence gate](PERFORMANCE-ANALYTICS.md#promotion-gates).
