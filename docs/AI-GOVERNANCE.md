# AI Governance

"Autonomous" = no per-order approval, *within* operator policy enforced outside the AI.

## Authority matrix
| Capability | Operator | Strategy/AI agents | Risk engine | Execution |
|---|---|---|---|---|
| Set bankroll, limits, kill switch, mode, live activation | ✔ (authenticated, typed confirm) | ✘ (no code path, no credential) | enforces | enforces |
| Create/modify strategy **versions** (RESEARCH/BACKTESTED states) | ✔ | ✔ propose | — | — |
| Promote/activate version | ✔ | ✘ | — | — |
| Write forecasts / evidence | ✔ | ✔ (validated) | — | — |
| Emit Intents (trade proposals) | — | ✔ | judges | — |
| Approve/shrink/reject | — | ✘ | ✔ | — |
| Place/cancel/amend orders | ✘ direct | ✘ direct | — | ✔ (only with decision id) |
| Flat-out liquidate | ✔ | ✘ | — | executes on operator command |
| Read data, run backtests, write reports | ✔ | ✔ | — | — |

## Mechanisms
1. **Two credentials**: `operator token` (UI/CLI; stored in OS secret store; required for `/operator/*` endpoints) and `agent token` (scoped: read, propose). Agent tokens cannot reach operator routes (separate router, separate middleware, tests).
2. **Policy store write path** exists only in `operator` service; DB role separation is not available in SQLite, so: policy tables written only by one module, `policy_versions` immutable + hash recorded in each decision, runtime verifies hash on load, file-ACL on `core.db` directory, tamper-evident `audit_log` hash chain. A local actor with file access is out of scope ([SECURITY](SECURITY.md)).
3. **Import isolation** (import-linter): `agents` cannot import `risk.policy_write`, `execution.live`, signer client.
4. **Tool restrictions**: any LLM tool surface exposes only: read market data, read own forecasts/performance, submit forecast, submit intent/proposal, create RESEARCH-state experiment. No raw SQL, no filesystem, no shell, no network except the evidence fetcher (allow-listed fetch by our code).
5. **Structured outputs only**; malformed/contradictory → rejected & logged; repeated malformed output trips an agent-level breaker.
6. **MCP**: optional, M10+. Upstream's MCP exposes trading tools; ours would expose *read + propose only*. MCP adds value only for external agent clients (e.g., desktop assistant querying forecasts); internal agents call Python interfaces directly. Never expose execution, policy or DB tools over MCP.
7. **Every agent action is logged** with agent id, model version, prompt hash.
8. **Self-modification ban**: agents cannot edit repo files that define policy/risk (CI `CODEOWNERS`-style path rule for the operator; agent branch → PR → operator merge).
9. **Budget**: LLM spend and request caps enforced in `agents` adapter (operator policy).

## Development-time agents (this repo)
Rules in [AGENTS.md](../AGENTS.md). Superpowers-style skills are used inside the *developer's* Claude session; nothing from them is vendored into the runtime. Evaluation in [REPOSITORIES](../research/REPOSITORIES.md).
