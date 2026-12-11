# Start Here

Autotrade-13-Poly: personal Polymarket intelligence + trading engine. Phase 0 = documentation only.

## Reading order
1. [STATUS](STATUS.md) — where the project is now, next actions.
2. [PROJECT-VISION](PROJECT-VISION.md) → [REQUIREMENTS](REQUIREMENTS.md)
3. [ARCHITECTURE](ARCHITECTURE.md) → [DATA-FLOW](DATA-FLOW.md) → [DATABASE-SCHEMA](DATABASE-SCHEMA.md)
4. Engines: [MARKET-INTELLIGENCE](MARKET-INTELLIGENCE.md) · [PROBABILITY-ENGINE](PROBABILITY-ENGINE.md) · [STRATEGY-ENGINE](STRATEGY-ENGINE.md) · [CAPITAL-ALLOCATION](CAPITAL-ALLOCATION.md) · [RISK-MANAGEMENT](RISK-MANAGEMENT.md)
5. Execution: [PAPER-TRADING](PAPER-TRADING.md) · [LIVE-EXECUTION](LIVE-EXECUTION.md) · [API-INTEGRATION](API-INTEGRATION.md)
6. Control: [AI-GOVERNANCE](AI-GOVERNANCE.md) · [SECURITY](SECURITY.md) · [PERFORMANCE-ANALYTICS](PERFORMANCE-ANALYTICS.md)
7. Delivery: [TESTING](TESTING.md) · [DEPLOYMENT](DEPLOYMENT.md) · [CONFIGURATION](CONFIGURATION.md) · [ROADMAP](ROADMAP.md)
8. Honesty: [KNOWN-LIMITATIONS](KNOWN-LIMITATIONS.md) · [DECISIONS](DECISIONS.md) · [UPSTREAM-AUDIT](UPSTREAM-AUDIT.md)
9. Research: [REPOSITORIES](../research/REPOSITORIES.md) · [POLYMARKET-API](../research/POLYMARKET-API.md) · [EXECUTION-RESEARCH](../research/EXECUTION-RESEARCH.md) · [PROBABILITY-MODELS](../research/PROBABILITY-MODELS.md) · [STRATEGY-RESEARCH](../research/STRATEGY-RESEARCH.md) · [AUTOTRADE-12-LESSONS](../research/AUTOTRADE-12-LESSONS.md)

## Glossary
| Term | Meaning |
|---|---|
| Market / condition | One binary question; two outcome tokens (Yes/No). Multi-outcome *events* group several markets (neg-risk). |
| Token | ERC-1155 outcome share; pays 1 pUSD if it wins, else 0. |
| p_mkt | Market-implied probability (mid or executable price). |
| p_hat | Our forecast probability. p_lo/p_hi = conservative bounds. |
| Edge | Net expected profit per share after fee, spread, slippage. |
| Intent | A strategy's *proposal* to trade. Not an order. |
| Decision | Risk engine's APPROVE/SHRINK/REJECT verdict on an intent. |
| Order | Approved, sized instruction sent to an adapter (paper or live). |
| Operator | The human owner. Only the operator changes policy. |
| Policy | Risk limits, bankroll, mode, kill switch. Stored apart from AI instructions. |
