# Cross-Asset Intelligence Engine (CAIE) — Reasoning Guide

## Architecture Overview

The **Cross-Asset Intelligence Engine (CAIE)** operates as FIOS's Global Market Transmission Desk.
It consumes macro signals (from `InstitutionalDecision`, `MarketRegimeReport`, and `MarketExpectationReport`) and deterministically models how shocks ripple across FX, Rates, Bonds, Equities, Commodities, Credit, Volatility, and Liquidity.

```
Economic Data → Departments → Expectations → Regime → Decision → CAIE → Portfolio / Execution
```

## Deterministic Transmission Methodology

Every macroeconomic trigger undergoes multi-order transmission decomposition:

- **1st Order Effects**: Direct monetary policy & discount rate impacts (e.g., US2Y yield repricing).
- **2nd Order Effects**: Currency differential shifts & valuation adjustments (e.g., USD appreciation, Gold pressure).
- **3rd Order Effects**: Cross-border debt squeezes, factor rotation, and credit spread adjustments (e.g., EM FX weakness, Growth equity repricing, Financial sector outperformance).

## Reasoning Graph

The `ReasoningGraph` provides step-by-step auditability for every cross-asset trade recommendation and risk alert, ensuring 100% explainability without LLM non-determinism.
