# Repository & Tool Evaluation

Criteria: relevance, maintenance, license, deps, security, compatibility, integration cost, overhead, long-term burden. **Maintenance/license for external items below are from general knowledge unless marked ✔ (verified this session) — verify (`gh api`, PyPI) before adoption (M1/M2).** Nothing is installed in Phase 0.

## Adopt (planned) — each needs a one-line verify at adoption
| Item | Reason | License (expected) | Notes |
|---|---|---|---|
| FastAPI + uvicorn + pydantic v2 | API + validated config/schemas | MIT/BSD | mainstream, small |
| httpx | async HTTP (upstream also uses it ✔) | BSD-3 | |
| websockets | Market WS | BSD-3 | alternative: httpx-ws; pick at M2 |
| keyring | Windows Credential Manager | MIT | review backend on Win10 |
| pytest, hypothesis, pytest-asyncio, respx | tests | MIT/MPL-2/BSD | |
| ruff, mypy, import-linter | lint/types/architecture contracts | MIT/BSD | import-linter is how risk independence is *proven* |
| pip-audit, gitleaks (CI) | dependency + secret scanning | Apache-2/MIT | |
| numpy (maybe scipy) | calibration/bootstrap | BSD | avoid scikit-learn/pandas initially (PAV/bootstrap hand-written) |
| React, Vite, TypeScript, a charting lib (uPlot or Recharts) | UI | MIT | choose chart lib at M6 |
| Playwright (dev-only) | e2e browser tests | Apache-2 | useful only for M6+; chromium is large; not a runtime dependency |
| `polymarket-client` (official unified SDK) | LIVE signing/orders | **license unverified** | M9 only; pin version; inside signer |

## Port (code with attribution)
`agent-next/polymarket-paper-trader` (MIT ✔) — orderbook math, parser quirks, test scenarios. See [UPSTREAM-AUDIT](../docs/UPSTREAM-AUDIT.md).

## Evaluate later / reject for now
| Candidate | Verdict |
|---|---|
| LangChain/LangGraph/CrewAI/AutoGen-style agent frameworks | **Reject** — heavy, opaque control flow conflicts with "no opaque AI decision"; use thin provider adapters |
| Anthropic/OpenAI SDKs | Adopt as optional adapters behind interface when OD-03 answered |
| MCP Python SDK (`mcp`) | Optional M10 only |
| vectorbt / backtrader / zipline | **Reject** — equity-bar oriented; our fills are order-book/binary-payout specific |
| scikit-learn | Defer; PAV/Platt trivial to own; adopt if calibrators grow |
| `py-clob-client`, `py-clob-client-v2` | Docs say legacy/replaced by unified SDK → prefer `polymarket-client` |
| Prediction-market analytics repos (various community bots/dashboards) | Not evaluated in depth (insufficient data); treat as idea sources only; never run third-party trading bots |
| Redis/Docker/Postgres | **Reject** (NFR-01) |
| Superpowers (Claude Code skills plugin) | Valuable in the *developer's* agent workflow (brainstorming, TDD, verification-before-completion); **not vendored**, not a runtime dep; AGENTS.md carries the binding rules |
| Caveman / Ponytail | Could not identify these tools (KL-13); no adoption |
| Performance profiling: `py-spy`, `pytest-benchmark`, `cProfile` | Dev-only, adopt when a measured need appears |
| Browser automation beyond Playwright | none needed |

## Dependency policy
Pinned + hashed lockfile; every addition updates this file in the same PR; `pip-audit` clean or exception documented; prefer stdlib.
