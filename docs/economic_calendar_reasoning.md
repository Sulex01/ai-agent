# Economic Calendar Intelligence Engine
## Architecture & Reasoning Guide

### Overview

The Economic Calendar Intelligence Engine (ECIE) is FIOS's **situational awareness layer**.
Its job is not to interpret released data — that belongs to the Economic Departments.
Its job is to give every downstream engine **advance context** about events that haven't happened yet.

---

### Core Philosophy

> Institutional traders don't wait for CPI to be released.
> Days before CPI they already know the risk, the positioning, the expected volatility, and the historical analogs.

ECIE operationalises this thinking deterministically.

---

### Architectural Position

```
Data Intelligence Platform (Sprint 18)
               │
               ▼
Economic Calendar Intelligence Engine  ← Sprint 19
               │
    ┌──────────┼──────────────┐
    │          │              │
Economic   Expectations    Regime
Departments   Engine        Engine
    │          │              │
    └──────────┼──────────────┘
               │
         Decision Engine
               │
       Validation Framework
               │
         Mission Control
```

---

### Importance Scoring Framework

| Score Range | Level    | Examples                          |
|-------------|----------|-----------------------------------|
| 90–100      | Critical | FOMC, CPI, NFP, PCE               |
| 75–89       | High     | GDP, ECB Rate, BOJ Rate, Retail   |
| 55–74       | Medium   | PMI, ISM, Housing, JOLTS          |
| 0–54        | Low      | Regional surveys, minor releases  |

---

### Risk Dimensions

Each release is scored across **5 risk dimensions**, weighted into an `overall_risk` score:

| Dimension       | Weight | Description                                              |
|-----------------|--------|----------------------------------------------------------|
| Volatility Risk | 30%    | Expected price movement magnitude                        |
| Narrative Risk  | 20%    | Probability of shifting the macro story                  |
| Surprise Risk   | 20%    | How often this indicator surprises vs consensus          |
| Policy Risk     | 15%    | Probability of changing central bank expectations        |
| Positioning Risk| 15%    | How crowded the market is ahead of the release           |

---

### Timeline Lifecycle

```
Scheduled → T-7D → T-3D → T-24H → T-1H → Released → Post Analysis → Archived
```

Each stage transition is **validated** by the `ReleaseStateMachine`. Invalid forward jumps raise `InvalidEventTransitionError`.

---

### Scenario Framework

Every release generates **five deterministic scenarios**:

| Scenario    | Typical Probability | Description                         |
|-------------|--------------------|----|
| Base Case   | ~40–50%            | Data inline with consensus           |
| Bull Case   | ~20–30%            | Data beats in a market-positive way  |
| Bear Case   | ~20–30%            | Data misses in a market-negative way |
| Tail Risk   | ~5–10%             | Extreme deviation                    |
| Black Swan  | ~1–3%              | Statistically impossible outcome     |

---

### Conflict Detection

Events within a **90-minute window** of each other are flagged as conflicts.
Only conflicts involving **MEDIUM or higher importance** events are surfaced to Mission Control.

---

### Week Classification

| Type                 | Trigger Condition                                |
|----------------------|--------------------------------------------------|
| High Volatility Week | 2+ Critical OR 1 Critical + 2 High events       |
| Medium Volatility    | 1 Critical OR 2 High events                      |
| Low Volatility       | 1 High OR 2 Medium events                        |
| Quiet Week           | Only low-importance events                       |
