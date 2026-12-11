# Upstream Audit — agent-next/polymarket-paper-trader

Audited 2026-12-11 from a clone of `main` @ `55bb35b` (v0.4.13). Method: read source (`pm_trader/`, tests, docs, CI), ran the default test suite locally. Not audited: live behaviour against the real API, GitHub issues/PRs/stars (GitHub API access to that repo was denied in this session → **insufficient data** for open issues).

## Facts
| Item | Finding |
|---|---|
| License | MIT (© 2025 agent-next). Reuse allowed with notice; keep `THIRD_PARTY_NOTICES.md` when code is adapted. |
| Size | `pm_trader/` ≈ 11.4k lines (py + 2 HTML UIs); whole repo ≈ 50k lines Python incl. tests, benchmark, leaderboard server |
| Deps | runtime: `click`, `httpx`, `mcp>=2,<3` only (lean). Python ≥ 3.10 |
| Tests | **Ran:** `pytest tests -m "not live"` → **1438 passed, 45 deselected** in 19 s (Python 3.13, fresh venv). Upstream claims 100% coverage gate (not re-measured here) |
| CI | test matrix 3.10–3.13, weekly `live` e2e, publish to PyPI/ClawHub/MCP registry, opencode bot, arena workflow |
| Persistence | SQLite WAL per account at `~/.pm-trader/<acct>/paper.db`; `BEGIN IMMEDIATE` atomic blocks (non-nesting) added after crash bug #69 |
| Scope | **Paper only; no wallet/keys/signing** (SECURITY.md). Binary yes/no outcomes; Kalshi paper venue added v0.4.12 |
| Activity | frequent patch releases through 2026-10 (v0.4.13); recent commits: remote MCP rate limits, Kalshi, doc-drift guards |

## Architecture (upstream)
`cli.py`/`mcp_server.py` → `engine.py` (orchestrator) → `api.py` (Gamma/CLOB/Data HTTP, 5-min metadata cache, no price/book cache), `db.py` (schema + atomic), `orderbook.py` (pure fill simulation), `orders.py` (limit-order CRUD/state), plus `analytics`, `backtest`, `benchmark`, `card`, `export`, `remote_auth` (multi-user OAuth/JWKS for HTTP MCP), `kalshi_api`.

## Classification
A = reuse directly · B = adapt · C = rewrite (use as reference) · D = do not use.

| Component | Existing implementation | Advantages | Limitations | Integration cost | Maintenance / security | Verdict |
|---|---|---|---|---|---|---|
| `orderbook.py` fill walker | pure functions; walks levels; FOK/FAK; per-level fee from `feeSchedule`; legacy bps fallback; min-fee rounding 5 dp | Pure, well-tested, correct fee curve per docs, tested against wire | **floats**; no tick/min-size awareness; fee-in-USDC assumption; legacy bps path uses deprecated model | Low | Small; no security surface | **B** — port algorithm to integer micro-units, drop legacy bps, add tick/min-size, keep tests as oracle |
| Fee formula `shares·rate·p(1−p)` | matches current docs verbatim | Verified vs docs 2026-12-11 | rates vary by category — taken from market `feeSchedule` (good) | trivial | — | **A** (re-implement; same math) |
| `api.py` Polymarket client | httpx, Gamma keyset pagination, CLOB book/midpoint/tick, Data v2 price history, tag-slug resolution, `_to_bool` | Encodes **wire facts** that differ from docs; defensive parsers | sync-only httpx; no rate budget; no WebSocket; uses deprecated `/fee-rate` (we avoid); returns floats; 5-min cache hides stale metadata risk | Medium | tracks API churn; weekly live tests help | **B** — rewrite as async client with rate budget + WS; carry over every parser quirk + fixtures |
| `db.py` / SQLite | WAL, `BEGIN IMMEDIATE` atomic context, tables: account, trades, positions, market_cache, limit_orders | Right transactional pattern | single mutable `account.cash REAL`; positions mutated in place; no ledger; trades not append-only; no order events; REAL money | Medium | — | **C** — keep the atomic pattern only; new double-entry ledger ([DATABASE-SCHEMA](DATABASE-SCHEMA.md)) |
| `engine.py` buy/sell | read market/book → simulate → atomic cash/trade/position write; availability checks under write lock; tradability gates | Race-safe pattern for the "same balance" case; good error taxonomy | one process-wide assumption; sells need shares-locked check (present); no strategy/risk/decision refs; no idempotency key; instant full-order semantics | Medium | — | **B/C** — reuse test scenarios & error taxonomy; reimplement behind `BrokerPort` |
| `orders.py` + `check_orders` | GTC/GTD; polling; partial remainder; cash reservation; terminal reject vs transient retry | Good state semantics (reserve cash, transient vs permanent errors) | **polled & instantaneous:** a resting buy fills as soon as best ask ≤ limit — no queue, no latency; manual `check` trigger; no cancel race | Medium | — | **C** — queue-based model ([PAPER-TRADING](PAPER-TRADING.md)); keep cash-reservation + error-class ideas |
| Resolution (`resolve_market`, `_determine_winner`) | needs `closed` + `umaResolutionStatus=="resolved"` + price ≥ 0.99 else `AmbiguousResolutionError`; atomic payout + cancel resting orders | Correct, conservative; encodes "no winner field" wire fact | uses price ≥0.99 not exact 0/1; no dispute/partial-payout (50/50, last-fair-price) handling; binary only | Low | — | **B** — adopt rule, add exact-0/1 + 50-50 + void handling |
| `analytics.py` | Sharpe, win rate, drawdown, resolution-aware stats | Reference definitions | float; daily-return Sharpe w/o significance gating; no calibration/Brier | Low | — | **C** — reference only |
| `backtest.py` | replays midpoint CSV with *synthetic* books | Quick strategy smoke test | synthetic depth ⇒ unrealistic fills; no point-in-time depth | Low | — | **D** for evaluation of edge; (**C** idea for harness) |
| `benchmark.py`, `pm_benchmark/` (LLM arena), `jev` | model-forecast benchmark + public leaderboard | Ideas for scoring LLM forecasters vs market | tied to their arena/leaderboard infra; resolved-only alpha | High | extra deps (providers) | **D** (code); **C** scoring ideas ([PROBABILITY-MODELS](../research/PROBABILITY-MODELS.md)) |
| `mcp_server.py` (1.6k lines, ~30 tools) | trading tools over MCP incl. place/cancel | Mature tool descriptions, error envelope sanitizing (`_err_from`) | exposes *execution* tools to agents — contradicts our boundary; heavy | Medium | MCP SDK 2.x churn | **D** as-is; **C** envelope + sanitizing pattern for our read/propose MCP (M10) |
| `remote_auth.py` | multi-user OAuth JWKS, rate limit, retention | Competent | multi-tenant, irrelevant to localhost single-user | High | big attack surface | **D** |
| `kalshi_api.py` | Kalshi venue | — | out of scope | — | — | **D** |
| `cli.py`, `card.py`, `export.py`, UI html | Click CLI, share cards, MCP-app HTML | — | different UX target | — | — | **D** (own React UI) |
| `leaderboard-*`, `.github` bots, publish workflows, mcpb, skill/plugin manifests | distribution/community infra | — | irrelevant; supply-chain surface | — | — | **D** |
| Tests (`test_orderbook`, `test_engine`, `test_orders`, `test_behavior`) | 1.4k tests | Rich scenario catalogue | tied to float API | Low | — | **B** — port scenarios as oracles |
| Process (AGENTS.md, doc-drift guards, live-bias tests) | disciplined | worth copying | — | — | — | **A** (ideas) |

## Verified wire facts
(From upstream `docs/agent-reference.md`, live-probed by them; to be re-verified by our M2 contract tests.) `/midpoint` → `{"mid": str}` · Gamma keyset order keys camelCase (`volumeNum`) · `tag_slug` ignored on `/markets` (resolve via `/tags/slug/{slug}`) · Gamma booleans as strings · `/clob-markets/{cid}` abbreviated keys (`c,t,mos,mts,mbf,tbf,fd`) · Data API v2 `prices-history` cursor semantics, oldest-first · **no explicit winner field**; resolved = `closed` + `umaResolutionStatus:"resolved"` + `outcomePrices` exactly `"0"/"1"` · fees per match, taker-only, 5 dp.

## Known bugs / limitations relevant to us
- Floats for money; per-account mutable cash.
- Limit-order fills are instantaneous on cross (optimistic).
- Orders are not idempotent; no decision/audit trace.
- Binary-only assumption (`yes`/`no`) — Polymarket neg-risk events have many binary markets; need event-level modelling.
- Uses a legacy fee-rate endpoint in `api.get_fee_rate` (docs now call it deprecated) — only a fallback in engine.
- `check_orders` swallows generic `Exception` as transient — hides bugs.
- No WebSocket; book fetched per call.

## Recommendation
**Do not fork.** New independent repo; vendor *ideas and test scenarios*, port `orderbook` + parser quirks under MIT with attribution, rewrite persistence/execution/risk. Revisit if upstream gains features we'd otherwise rebuild (e.g., WS book).
