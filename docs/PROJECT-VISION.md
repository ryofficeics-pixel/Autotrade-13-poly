# Project Vision

## Purpose
A personal engine that, without per-order human approval, finds Polymarket mispricings, estimates its own probabilities, trades only when **net** expected value clears a conservative bar, manages the resulting positions, and measures itself honestly.

## What makes it different from the upstream paper trader
The [upstream](UPSTREAM-AUDIT.md) is a simulator toolbox for agents that supply their own judgement. We add: an independent probability layer with calibration, an EV engine, capital allocation, a risk gateway AI cannot override, a separate live adapter, and an audit trail for every decision.

## Goals
- G1 Paper trading on real data with honest fills (spread, depth, fees, partial fills, queue assumptions).
- G2 Forecasts recorded pre-outcome and scored (Brier, log loss, calibration vs. market baseline).
- G3 Autonomous operation inside operator policy; hard limits enforced outside the AI.
- G4 Optional LIVE adapter, disabled by default, gated by eligibility checks and explicit activation.
- G5 One-command local start on Windows 10; no mandatory cloud services.

## Non-goals
Multi-user hosting · mobile app · HFT/latency racing · market making as a primary strategy (maybe later) · leverage/shorting beyond buying the opposite outcome · circumventing platform rules.

## Anti-goals (failure even if it "works")
- Reporting simulated profit as skill without out-of-sample evidence.
- An AI that can loosen its own limits.
- Fills assumed at displayed price.
- Paper and live P&L visually confusable.
- Silent strategy changes.

## Success criteria
Defined in [PERFORMANCE-ANALYTICS](PERFORMANCE-ANALYTICS.md#promotion-gates): paper results beating the market-price baseline on log loss with a confidence interval excluding zero, positive net EV after realistic costs over a pre-registered sample, zero risk-limit breaches, reconciliation clean.

## Honest prior
Prediction markets are reasonably efficient; most retail edge claims do not survive costs. The default expectation is "no demonstrated edge"; the system must be able to *report that* rather than hide it. See [KNOWN-LIMITATIONS](KNOWN-LIMITATIONS.md).
