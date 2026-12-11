# Deployment (Windows 10, localhost)

## Target experience
`start.bat` (or `scripts\start.ps1`): create/refresh venv → run migrations (after backup) → start engine + API on `127.0.0.1:8765` → open browser. `stop.bat` stops them. A lock file refuses a second engine on the same data dir.

## Requirements
Windows 10 22H2 · Python 3.12 (64-bit) · Git · Node 20 LTS **only to build the frontend** (prebuilt `web/dist` may be attached to releases so runtime needs no Node).

## Layout
Code: the repo. Data: `%LOCALAPPDATA%\Autotrade13\data\` (`core.db`, `market.db`, `snapshots/`, `exports/`, `backups/`) — **not** in OneDrive/synced folders. Secrets: Credential Manager. Logs: `%LOCALAPPDATA%\Autotrade13\logs\` rotating, redacted.

## Operations
- Autostart (optional): Task Scheduler "At log on", restart on failure, no run-time limit. Power plan: no sleep while trading (sleep = data gaps; engine treats gaps as stale and halts entries until fresh).
- Windows Update/reboot: engine recovers; open LIVE orders reconciled before trading resumes.
- Firewall: no inbound rule; verify listener bound to 127.0.0.1.
- Antivirus: exclude the data dir from real-time scan only if lock/perf issues (operator choice).
- Backups: automatic before migrations + daily `core.db` copy (SQLite online backup API), keep 14.
- Health page: engine heartbeat, data freshness, WS state, rate budget, DB integrity, last reconcile, mode, kill state.
- Mode safety: default `mode=PAPER`; LIVE needs [activation](LIVE-EXECUTION.md#eligibility--never-assume-api-connectivity-means-trading-is-permitted); restart does **not** re-enable LIVE automatically unless `live.resume_on_restart=true` (default false).

## Not used
Docker, Redis, Postgres, cloud services. Revisit only via an ADR in [DECISIONS](DECISIONS.md).
