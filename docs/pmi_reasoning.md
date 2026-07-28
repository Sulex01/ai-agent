# PMI Intelligence Reasoning Specification

This document details the decision rules, scoring metrics, sector rotation frameworks, and cross-asset logic implemented in the **PMI Intelligence Department** (`PMIDepartment`).

---

## 1. Overview & Architecture

The PMI Department acts as the **Business Activity Research Desk** within FIOS. PMI (Purchasing Managers' Index) is a diffusion index where > 50 indicates expansion and < 50 indicates contraction. The department synthesizes the Composite, Manufacturing, and Services indices, along with their underlying sub-components, to predict GDP momentum, corporate earnings, and sector performance.

---

## 2. Core Analyzers & Logic Matrices

### 2.1 PMI Trend & Expansion Status
Evaluates the absolute level and month-over-month rate of change:
* **Strong Expansion**: PMI $\ge$ 55.0
* **Moderate Expansion**: 50.0 $\le$ PMI $<$ 55.0
* **Mild Contraction**: 45.0 $\le$ PMI $<$ 50.0
* **Severe Contraction**: PMI $<$ 45.0
* **Trend**: Differentiates between *Accelerating*, *Stable*, *Slowing*, or *Recovery* based on the change from the prior month.

### 2.2 New Orders Demand Signal
New Orders are the most forward-looking component of the PMI release.
* **Strong**: $\ge$ 56.0
* **Healthy**: 51.0 - 55.9
* **Neutral**: 48.0 - 50.9
* **Weak**: 44.0 - 47.9
* **Collapsing**: $<$ 44.0

### 2.3 Forward Looking GDP & Corporate Earnings Outlook
* **GDP Outlook**: A composite PMI above 54.0 with strong New Orders signals **Strong Growth**. A print below 47.0 signals **Recession Risk**.
* **Corporate Earnings**: High PMI combined with Prices Received outpacing Prices Paid leads to **Strong Margin Expansion & Capex Growth**. Conversely, PMI below 48.0 indicates **Revenue Compression & Margin Pressure**.

### 2.4 Supply Chain & Inflation Pressure
* **Supply Bottlenecks**: Indicated by Supplier Deliveries or Backlogs exceeding 55.0.
* **Inventory Flow**: Evaluates whether inventories are in liquidation ($< 45.0$) or accumulation ($\ge 53.0$).
* **Cost Push Inflation**: Detected when Prices Paid surges above 60.0.

---

## 3. Cross-Asset & Sector Rotation Impact Mapping

| Asset / Sector | Bullish / Expansion ($\ge$ 50) | Bearish / Contraction ($<$ 48) |
| :--- | :--- | :--- |
| **USD Index** | Bullish (Growth outperformance) | Bearish (Growth deceleration) |
| **EURUSD / GBPUSD** | Bearish | Bullish |
| **US 2Y / 10Y Yields** | Yields Rise (Stronger growth) | Yields Fall (Recession fears) |
| **Dr. Copper** | Bullish (Industrial demand) | Bearish (Factory slowdown) |
| **S&P 500 / NASDAQ** | Bullish (Earnings expansion) | Bearish (Earnings compression) |
| **Favored Sectors** | Technology, Industrials, Financials, Materials | Utilities, Consumer Staples, Healthcare |
| **Unfavored Sectors** | Utilities, Consumer Staples | Industrials, Materials, Consumer Discretionary |
