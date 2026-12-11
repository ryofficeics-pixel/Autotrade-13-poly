# Testing

Continuous, with each milestone's acceptance criteria in [ROADMAP](ROADMAP.md). **A test counts only if it ran; CI output is the record.** Live-network tests are marked `live`, excluded from the default gate, run deliberately/weekly. No live-money account is used in any test.

## Layers (directory = `tests/<layer>`)
| Layer | Scope |
|---|---|
| `unit` | money, EV, Kelly, fee curve, calibration math (hypothesis property tests) |
| `risk` | every limit, breaker clear/trip, policy immutability, "no intent sequence breaches caps" (property-based) |
| `execution` | order state machine, idempotency, `Unknown` handling, duplicate requests, same-balance double-spend |
| `simulation` | book walking, partial fills, queue model, expiry, resolution/settlement vs golden fixtures |
| `integration` | DB transactions, migrations up/down-compat, ledger balance, crash-injection |
| `contract` | Gamma/CLOB/Data/WS parsers vs recorded fixtures; `live` variants vs the real wire |
| `stress` | concurrency (threads/async), WS flood, large books, DB lock contention |
| `security` | secret scan, auth/route isolation, Host/CSRF |
| `e2e` | browser (Playwright) against a seeded paper engine with a fake exchange |

## Mandatory dangerous-scenario tests
Two orders racing for one balance · partial fill then cancel · network failure after submit · duplicate execution request · wrong/ambiguous market resolution (proposed vs resolved; dispute) · stale book · empty/thin book · DB failure mid-settlement (rollback + idempotent retry) · malformed/contradictory LLM output · agent attempts to exceed/alter limits · WS gap · clock skew · restart with open orders · kill switch during fill · policy file tampering detected.

## Determinism
Injected clock/UUID/RNG; recorded API fixtures in `tests/fixtures/`; seeded simulations; no wall-clock sleeps.

## Tooling
`pytest`, `hypothesis`, `pytest-asyncio`, `respx` (httpx mocking), `ruff`, `mypy --strict` on `core/ev/risk/execution`, `import-linter`, `pip-audit`; Playwright for e2e **from M6 only** (dev dependency; evaluated in [REPOSITORIES](../research/REPOSITORIES.md)). Coverage gate on `ev`, `risk`, `execution`, `portfolio` ≥ 95% branch; others tracked, not gamed.

## CI (GitHub Actions, `windows-latest` + `ubuntu-latest`)
lint → types → import contracts → unit/risk/execution/simulation/integration → security → (e2e on Windows) → docs link check. Windows is the target OS; at least one job must run there.

## Docs checks (today)
`python scripts/check_docs.py` — relative links, anchors, placeholder markers (the usual to-do/filler words), required files. Run in CI by `.github/workflows/docs.yml`.
