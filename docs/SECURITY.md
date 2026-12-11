# Security

## Threat model (summary)
| Threat | Mitigation |
|---|---|
| Key/credential leak (repo, logs, prompts) | OS secret store, `.gitignore`, secret scanning in CI + pre-commit, log redaction, never in config files |
| AI tampers with limits/state | authority matrix + import isolation + immutable hashed policy ([AI-GOVERNANCE](AI-GOVERNANCE.md)) |
| Prompt injection via web/market text | evidence = data block, quote-substring validation, no action-capable tools |
| Malicious dependency | minimal deps, pinned + hashed lockfile, review before adoption, Dependabot/audit in CI |
| Local web UI abuse (CSRF/DNS rebinding/other local process) | bind 127.0.0.1 only; Host header allow-list; random operator token (header, not cookie) for state-changing routes; CORS closed; no wildcard origins |
| Duplicate/ghost orders | persisted `client_order_id`, `Unknown` state, reconciliation |
| Signing abuse | isolated signer, per-order validation, signed risk-decision tokens, no generic sign API |
| Stale/poisoned market data | freshness gates, cross-check Gamma vs CLOB, sanity bounds |
| DB corruption | WAL, backups before migrate and daily, `integrity_check` at start, DB outside OneDrive/synced folders |
| Local admin/malware on the PC | **out of scope** (accepted); mitigated by minimal live balance in the trading wallet |

## Secrets
- Windows Credential Manager via `keyring` (DPAPI-backed, per Windows user) — adoption decision in [REPOSITORIES](../research/REPOSITORIES.md). Fallback: user-ACL file under `%LOCALAPPDATA%\Autotrade13\secrets\`.
- Separate stores/names: `market-data` (none needed), `llm-provider-key`, `operator-token`, `agent-token`, `polymarket-api-creds`, `wallet-key` (signer only).
- Use a **dedicated trading wallet** funded only with the bankroll; never the operator's main wallet. Prefer a session key / Deposit Wallet scoped signer if SDK supports (docs mention scoped session keys up to 180 days) **[verify at M9]**.
- Repo ships `.env.example` with names only.

## Network
Outbound HTTPS/WSS to Polymarket hosts, LLM provider (optional), evidence sources (allow-listed fetcher with size/time limits, no redirects to private IPs). No inbound beyond 127.0.0.1.

## Compliance boundary
No geoblock evasion, no VPN/proxy tooling, no multi-account tricks. Eligibility = [LIVE-EXECUTION](LIVE-EXECUTION.md#eligibility--never-assume-api-connectivity-means-trading-is-permitted).

## Security testing
Secret-regex test over repo; operator-route auth tests; agent-token negative tests; Host-header/CSRF tests; fuzz LLM output parsers; dependency audit (`pip-audit`) in CI; signer protocol tests (bad specs rejected).
