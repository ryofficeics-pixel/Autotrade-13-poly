# Lessons from Autotrade-12

Source: `ryofficeics-pixel/Autotrade-12` (private; read 2026-12-11, `main` @ `ed3cd5d`, docs + AGENTS.md + source layout; Solana memecoin paper trader, Phase 0 docs then partial Phase 1 code). Different market domain; process lessons carry over.

## Reuse (adapted here)
- AGENTS.md hard-prohibition + phase-gate pattern → our [AGENTS.md](../AGENTS.md).
- Invariants list (INV-xx) enforced in code + regression tests → our schema/tests; added INV-21 (reconciliation).
- Risk independent of strategy, enforced by import rules and `risk_decision_id` FK → ADR-007.
- Strategy versioning/approval lifecycle (RESEARCH → … → ACTIVE, approved ≠ active) → [PERFORMANCE-ANALYTICS](../docs/PERFORMANCE-ANALYTICS.md#promotion-gates).
- Integer money, UTC injected clock, append-only financial tables, `core.db`/`market.db` split.
- Windows one-click `start.bat`/`stop.bat`, lock file, data under `%LOCALAPPDATA%` outside OneDrive.
- Honest audit report listing own limitations (non-independent review).

## Avoid
- Over-built documentation (96 files) before any measurement; many open "needed by Phase 1" items. We keep ~35 files and mark unverified facts explicitly.
- Provisional-risk deadlock: risk set PROVISIONAL blocked all entries until an "interim signing" ritual. We allow PAPER on flagged defaults; LIVE requires approval.
- Breaker that could never clear (consecutive-loss counter) — fixed there after a backtest; we specify clear conditions up front and test them.
- SQL scattered outside storage ("implementation debt"); no pre-migration backup; partial fills unsupported at first → we require them in M3.
- Single-provider timestamp blindness: providers gave no source timestamps; we gate on our own receive time and WS sequence.

## Not verified
Whether Autotrade-12's later code quality matches its docs (code not audited), and its test results (not run).
