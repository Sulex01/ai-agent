# Retail Sales & Consumer Intelligence Reasoning

This document details the deterministic decision rules, logic engines, and configuration thresholds powering the **Retail Sales Intelligence Department** (Consumer Economy Research Desk).

---

## 1. Consumer Behavior Engine

Unlike standard data analysis, the FIOS Consumer Economy Research Desk classifies *how* consumers are acting, not just *how much* they are spending. 

### Classifications:
* **Credit Dependent Spending**: Triggered when credit card spending growth surpasses the threshold (`10.0%`). Suggests unsustainable consumption that cannot be supported by organic income.
* **Savings Supported Spending**: Triggered when the savings rate drops significantly (e.g., `<-2.0%`). Indicates consumers are dipping into savings to maintain lifestyles.
* **Luxury Spending / Trading Up**: Occurs when discretionary growth vastly outpaces essential growth (`>1.5%`) and essentials remain positive. Highlights a confident, high-income consumer.
* **Price Sensitive Consumer / Trading Down**: Occurs when essential spending growth outpaces discretionary, and discretionary drops below `-0.5%`. Suggests consumers are cutting luxuries to afford necessities.
* **Financially Stressed Consumer**: Both essential and discretionary spending are contracting (`< 0%`). Suggests broad economic pain.

---

## 2. Institutional Consumer Strength Score

The `ConsumerStrengthScore` (0-100) quantifies the absolute health of the US Consumer based on spending velocity and balance sheet health.

* **Score Calculation**:
    * Baseline: `50`
    * +15 for Strong MoM Growth (`>= 0.8%`)
    * +15 for Strong YoY Growth (`>= 5.0%`)
    * +10 for Strong Control Group Growth
    * +10 for Healthy Savings Rate (`>= 5.0%`)
    * +10 for Low Debt Service Ratio (`<= 9.5%`)
    * Penalties applied symmetrically for weak growth or financial stress.

---

## 3. Retail Momentum Engine

Institutional economists rely on moving averages to strip out seasonality. FIOS measures:
* **1M, 3M, 6M, 12M Momentum**:
    * **Strong**: `>= 0.8%`
    * **Expansion**: `> 0.0%`
    * **Slowing**: `> -0.3%`
    * **Contraction**: `<= -0.3%`

---

## 4. GDP Contribution Engine

Retail sales (specifically the Control Group) represent roughly 68% of US GDP (Personal Consumption Expenditures). 
The department calculates a quantitative `EstimatedQuarterlyGDPImpact` by multiplying the Control Group Growth by a multiplier (`0.68`).

* **Strong Positive**: impact `>= 0.5%`
* **Severe Drag**: impact `<= -0.5%`

---

## 5. Inflation & Corporate Revenue Transmission

### Inflation Impact
* **Demand Pull Inflation**: High Control Group growth (`> 0.8%`) coupled with strong behavior.
* **Consumption Driven Inflation**: Spending is high, but driven by credit cards.

### Corporate Earnings
* **Margin Expansion**: High confidence in Discretionary sectors when consumers are "Trading Up".
* **Margin Compression**: Rotation into Staples and Utilities when consumers are "Trading Down".
