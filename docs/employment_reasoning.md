# Employment Reasoning Specification

This document details the decision rules, thresholds, policy mapping, and asset impact logic implemented within the **Employment Intelligence Department** (`EmploymentDepartment`).

## 1. Overview
The Employment Department treats labor releases as a unified **Jobs Friday Event**, synthesizing Nonfarm Payrolls (NFP), Unemployment Rate, Average Hourly Earnings (AHE), Payroll Revisions, Labor Participation, and JOLTS data into a coherent institutional view.

---

## 2. Core Analyzers & Logic Matrices

### 2.1 Labor Market Heat Score (0-100)
Combines NFP, Wage Growth (AHE), and Unemployment into a single institutional metric:
* **> 90**: Extremely Overheated
* **76 – 90**: Overheated
* **56 – 75**: Tight
* **46 – 55**: Balanced
* **26 – 45**: Cold
* **0 – 25**: Very Cold

### 2.2 Labor Market Balance Analyzer (Demand vs. Supply)
* **Demand**: Measured via JOLTS Openings (> 8,500k = High, < 7,000k = Weak).
* **Supply**: Measured via Labor Force Participation Rate (> 62.8% = High, < 62.2% = Low).
* **Balance Outcome**:
  * High Demand + Low Supply → **Labor Shortage** (Wage inflation pressure)
  * Weak Demand + High Supply → **Labor Slack** (Dovish bias / Disinflation)
  * Otherwise → **Balanced**

### 2.3 Payroll Revision Analyzer
Evaluates net revisions from prior periods:
* Net revision < -50k: **Significant Downward Revisions** (softening underlying momentum)
* Net revision > +50k: **Significant Upward Revisions** (strengthening momentum)

### 2.4 Federal Reserve Dual Mandate Analyzer
Interprets the interaction between labor heat and inflation objectives:
* **Overheated + High Inflation**: Fed remains Hawkish (Yields & USD up, Equities down).
* **Cold + Cooling Inflation**: Fed can Ease (Yields & USD down, Equities up).
* **Cold + High Inflation**: Stagflation Risk (Hawkish bias due to sticky inflation).

---

## 3. Cross-Asset Impact Mapping

| Asset Class / Ticker | Hawkish Bias / Overheated | Dovish Bias / Cooling |
| :--- | :--- | :--- |
| **USD Index** | Bullish | Bearish |
| **EURUSD / GBPUSD** | Bearish | Bullish |
| **USDJPY** | Bullish | Bearish |
| **US 2Y / 10Y / 30Y Yields** | Bullish (Yields Up) | Bearish (Yields Down) |
| **Gold / Silver** | Bearish | Bullish |
| **S&P 500 / NASDAQ** | Bearish (Valuation Pressures) | Bullish (Lower Discount Rate) |
| **Russell 2000** | Bearish (Credit Costs) | Bullish |
