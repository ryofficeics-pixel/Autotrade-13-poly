# Configuration

Three separated stores — *separation is a security property*:

| Store | Contents | Who writes | Format |
|---|---|---|---|
| `config/app.toml` | non-secret runtime settings: ports, cadences, filters, sim assumptions, data paths | operator/dev | TOML, validated by pydantic |
| **Policy** (`policy_versions` in `core.db`; seeded from `config/policy.example.toml`) | bankroll, risk limits, kill/halt policies, mode flags, LLM budget | **operator only** | immutable versions, hashed |
| `config/strategies/*.toml` → `strategy_versions` | per-strategy params | operator (agents may add RESEARCH versions) | frozen on promotion |
| Secrets | keys/tokens | operator via CLI | OS secret store |

## Example `config/app.toml` (illustrative; defaults PROVISIONAL)
```toml
[general]
mode = "PAPER"                 # LIVE only via operator activation, not this file
[server]
host = "127.0.0.1"
port = 8765
[market_data]
universe_refresh_s = 300
watchlist_size = 200
book_max_age_s = 10
min_volume_24h_usd = 5000
min_liquidity_usd = 2000
max_spread = 0.06
ttr_min_hours = 6
ttr_max_days = 120
categories = ["politics","crypto","economics","tech","ai","sports","world","business","science"]
[paper_sim]
latency_ms = 500
queue_pessimism = 1.0
fill_on_touch = false
virtual_bankroll_usd = 1000    # example only; operator chooses
[probability]
shrink_to_market_weight = 0.3
min_interval_halfwidth = 0.05
min_resolved_for_calibration = 50
llm_budget_usd_per_day = 0     # 0 = LLM disabled
```
## Example policy (operator-authored; **no default bankroll for LIVE**)
```toml
[bankroll]
paper_usd = 1000        # virtual
live_usd  = ""          # unset => LIVE refuses to start
[limits]
max_daily_loss_pct = 5.0
max_drawdown_pct = 20.0
max_market_pct = 5.0
max_event_pct = 8.0
max_deployed_pct = 50.0
max_order_pct = 2.0
min_edge = 0.03
kelly_fraction = 0.25        # validator rejects > 0.5
[halt_policy]
daily_loss = "HALT_ENTRIES"
drawdown   = "PROTECT_POSITIONS"
kill       = "CANCEL_OPEN"
```
Validation: unknown keys rejected; out-of-range values rejected; policy change = new version + `operator_events` row + restart-free hot load after hash check.
