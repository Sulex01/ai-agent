# Market Regime Intelligence Engine - Reasoning & Methodology

The **Market Regime Intelligence Engine** acts as the meta-intelligence synthesis layer inside FIOS. Sitting directly above individual economic departments (Inflation, Employment, GDP, PMI, Retail Sales, Housing, Central Bank) and below the Institutional Decision Engine, it synthesizes single-department decisions into a multi-dimensional macroeconomic regime.

---

## 1. Multi-Dimensional Classification

The engine classifies seven distinct, concurrent macroeconomic dimensions:

1. **Economic Regime**: Expansion, Late Expansion, Slowdown, Recession, Recovery
2. **Inflation Regime**: Deflation, Disinflation, Moderate Inflation, High Inflation, Stagflation
3. **Monetary Regime**: Aggressive Tightening, Restrictive, Neutral, Easing, Aggressive Easing
4. **Liquidity Regime**: Abundant, Normal, Tight, Liquidity Crisis
5. **Risk Appetite Regime**: Risk On, Neutral, Risk Off, Flight To Safety, Panic
6. **Credit Regime**: Easy Credit, Normal Credit, Tight Credit, Credit Crisis
7. **Volatility Regime**: Low, Normal, Elevated, Extreme

---

## 2. Core Engines & Deterministic Logic

*   **Generic Classifier Base (`BaseRegimeClassifier`)**: Provides the abstract interface for specialized regime engines (FX, Commodities, Crypto, Equities) to inherit from.
*   **Probability Engine**: Computes a normalized probability distribution across potential macro regimes, guaranteeing the total equals exactly 100%.
*   **Forecast Engine**: Predicts the next expected regime, key triggers (e.g. housing cooling, policy tightening), expected duration, and confidence.
*   **Transition Engine**: Models the step-by-step state trajectory from `FromRegime` -> `ToRegime`.
*   **Regime Memory Engine**: Tracks historical timeline, previous regime, transition history, duration, stability, and driver shifts over time.
*   **Cross-Asset Engine**: Formulates institutional expectations across 22+ asset classes, rates, FX pairs, and sector ETFs.
*   **Portfolio Engine**: Recommends high-conviction portfolio tilts (e.g. Overweight USD, Underweight Duration, Rotate into Defensive Sectors).
*   **Confidence & Health Engines**: Calculates the single **Macro Health Score (0-100)** alongside **Regime Stability** and **Transition Risk %**.
*   **Reasoning Engine**: Produces linear reasoning chains and structured **ReasoningGraph** objects for UI visualization.

---

## 3. Output Contracts

The engine outputs two complementary contracts:
1. `MarketRegimeReport`: Deep research contract for institutional decision engines and reports.
2. `MarketRegimeDashboard`: Compact, pre-aggregated contract formatted for immediate rendering in Mission Control dashboards.
