# Inflation Intelligence Reasoning Framework

This document serves as the institutional reference for the FIOS Inflation Department. It details the rules, thresholds, causal relationships, and asset impact matrices used to evaluate inflation indicators deterministically.

## 1. Indicator Coverage
The department evaluates the following inflation indicators from the Financial Ontology:
- **Consumer Price Index (CPI)**
- **Core CPI**
- **Producer Price Index (PPI)**
- **Core PPI**
- **Personal Consumption Expenditures (PCE)**
- **Core PCE**

## 2. Core Analyzers

### 2.1 Inflation Surprise Analyzer
Compares the `actual` release against the consensus `forecast`.
- **Positive Surprise**: `actual - forecast >= 0.2%`
- **Negative Surprise**: `actual - forecast <= -0.2%`
- **Inline / Neutral**: `|actual - forecast| < 0.2%`

### 2.2 Historical Context & Trend Analyzer
Analyzes sequential indicator releases to determine the trajectory:
- **Accelerating**: `actual > previous`
- **Decelerating**: `actual < previous`
- **Stable**: `actual == previous`
- Tracks multi-month highs/lows and consecutive movements.

### 2.3 Inflation Persistence Analyzer
Distinguishes between temporary base effects and structural inflation:
- If **Core CPI > Headline CPI**, inflation is considered **Structural / Persistent**.
- Otherwise, it is deemed **Temporary / Base Effects**.

### 2.4 Inflation Pressure Analyzer
A heuristic assessing absolute inflation against the central bank target (assumed 2.0%):
- **Extreme**: `actual > target + 2.0%`
- **High**: `actual > target + 1.0%`
- **Moderate**: `actual > target`
- **Low**: `actual <= target`

## 3. Policy Impact (Causal Reasoning)
The core logic linking inflation to central bank action:
- **Hawkish Policy Bias (Bullish for Rates/USD)**: High/Extreme Pressure + Accelerating Trend.
- **Dovish Policy Bias (Bearish for Rates/USD)**: Low Pressure + Decelerating Trend.
- **Neutral Policy Bias**: Stable Trend near Target.

## 4. Cross-Asset Impact Matrix
When the central bank policy bias is **Hawkish** (Rates High):

| Asset Class   | Specific Asset | Impact | Causal Reasoning |
|---------------|----------------|--------|------------------|
| **Currency**  | USD            | Bullish| Yield advantage drives capital flows into USD. |
| **Currency**  | EUR/USD        | Bearish| Rate divergence favors the dollar. |
| **Currency**  | USD/JPY        | Bullish| Widening interest rate differentials pressure the Yen. |
| **Bonds**     | US 2Y Treasury | Bullish| Short-end yields price in higher terminal rate. *(Note: Yield Bullish = Price Bearish)* |
| **Bonds**     | US 10Y Treasury| Bullish| Long-end yields rise on structural inflation premia. |
| **Commodities**| Gold          | Bearish| Higher real yields suppress demand for zero-yielding gold. |
| **Equities**  | S&P 500        | Bearish| Higher discount rates pressure equity valuations. |

*(For Dovish policy, reverse the directional impacts).*

## 5. Confidence Model
Confidence is not judged by an LLM but calculated algorithmically as a weighted sum:
1. **Evidence Quality** (Max 30%): Intrinsic quality of the indicator (CPI = Tier 1).
2. **Indicator Agreement** (Max 30%): Confirmation across correlated indicators (e.g., CPI rising concurrently with PPI).
3. **Historical Reliability** (Max 20%): Historical non-revision rates of the data source.
4. **Data Completeness** (Max 20%): Availability of all required sub-indicators.

## 6. Scenario Analysis
Every DepartmentDecision contains deterministic scenarios inside `metadata["scenarios"]`:
- **Base Case**: Sticky inflation, rates hold higher for longer.
- **Bull Case**: Rapid disinflation, central bank pivots to cuts.
- **Bear Case**: Re-acceleration of inflation via energy/supply shocks, forcing resumed hikes.
