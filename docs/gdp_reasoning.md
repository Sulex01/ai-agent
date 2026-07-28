# GDP Intelligence Reasoning Specification

This document details the decision rules, composition models, business cycle frameworks, and cross-asset logic implemented in the **GDP Intelligence Department** (`GDPDepartment`).

---

## 1. Overview & Architecture

The GDP Department acts as the official **Growth Research Desk** inside FIOS. It evaluates headline GDP growth (QoQ & YoY), component contributions (Consumption, Investment, Government, Net Exports, Inventories), productivity, business cycle phases, and recession probabilities.

---

## 2. Core Analyzers & Frameworks

### 2.1 GDP Composition & Contribution Analysis
$$GDP = C + I + G + (X - M)$$
* **Consumer Spending ($C$)**: Primary driver (~70% of US GDP).
* **Business Investment ($I$)**: High-quality growth driver indicating future capacity expansion.
* **Government Spending ($G$)**: Fiscal policy contribution.
* **Net Exports ($X - M$)**: Trade contribution.
* **Inventories**: Volatile component; inventory-driven growth is classified as **Weak / Low Sustainability**.

### 2.2 Demand Quality Classification
* **Balanced Growth**: High Consumption ($C \ge 1.5\%$) + High Investment ($I \ge 0.8\%$).
* **Consumption Driven**: Consumer spending dominates growth.
* **Investment Driven**: Business capex dominates growth (Highly Sustainable).
* **Inventory Driven**: Temporary inventory accumulation (Low Sustainability).

### 2.3 Business Cycle Phases
* **Early Expansion**: Rapid recovery following contraction.
* **Mid Expansion**: Sustained growth led by Investment and Consumption.
* **Late Expansion**: Decelerating growth, capacity constraints emerge.
* **Peak**: Maximum growth output before slowdown.
* **Slowdown**: Below-trend positive growth.
* **Contraction / Recession**: Negative GDP growth.

### 2.4 Recession Probability Engine
* **< 20%**: Soft Landing / Strong Growth.
* **20 – 49%**: Slowdown Warning.
* **50 – 79%**: High Recession Risk / Contraction.
* **$\ge$ 80%**: Technical / Deep Recession (Consecutive negative quarters).

---

## 3. Cross-Asset Impact Logic

| Asset | Bullish Growth ($\ge 2.5\%$) | Bearish / Weak Growth ($< 1.0\%$) |
| :--- | :--- | :--- |
| **USD Index** | Bullish (Relative Growth Outperformance) | Bearish |
| **EURUSD / GBPUSD** | Bearish | Bullish |
| **USDJPY** | Bullish (Yield Differentials Widen) | Bearish |
| **US 2Y / 10Y / 30Y** | Yields Rise (Lower Rate Cut Risk) | Yields Fall |
| **Gold & Silver** | Bearish (Higher Real Rates) | Bullish (Safe Haven) |
| **Crude Oil** | Bullish (Energy Demand Expansion) | Bearish |
| **S&P 500 / NASDAQ** | Bullish (Corporate Earnings Growth) | Bearish |
| **Russell 2000** | Bullish (Domestic Small-Cap Revenues) | Bearish |
