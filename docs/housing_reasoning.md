# Housing Intelligence Reasoning

This document details the deterministic decision rules, logic engines, and configuration thresholds powering the **Housing Intelligence Department** (Housing & Real Estate Research Desk).

---

## 1. The Monetary Policy Transmission Chain

The Housing Department is uniquely designed to model the macroeconomic transmission mechanism.
Rather than analyzing individual indicators in isolation, it links them into a complete reasoning chain via the **Housing Transmission Engine**:

1. **Mortgage Rates**: The Fed raises rates -> Mortgage rates increase (e.g., `> 7.0%`).
2. **Affordability**: High rates and prices cause the Affordability Index to drop (e.g., `< 90`).
3. **Demand**: Mortgage applications and home sales decline (Demand Collapse).
4. **Construction**: Housing starts and building permits contract as homebuilders pull back.
5. **Wealth Effect**: Flattening or declining home prices generate a "Negative Wealth Effect".
6. **Broad Economy**: Slower construction hits employment, and negative wealth hits retail spending.

---

## 2. Institutional Housing Engines

### Housing Cycle Engine
Combines Construction, Demand, and Prices to identify the exact stage of the real estate cycle:
*   **Expansion**: Strong construction + Strong demand.
*   **Peak**: Moderate construction + Balanced demand.
*   **Cooling**: Demand slows, prices stabilize, construction slows.
*   **Correction**: Contracting construction + Weak demand.
*   **Recession**: Contracting construction + Demand collapse + Declining prices.
*   **Recovery**: Balanced demand + Stable prices after a recession.

### Housing Strength Score (0-100)
A quantitative index measuring absolute housing strength:
*   **Base Score**: `50`
*   **+15**: Strong Construction
*   **+15**: Strong Demand
*   **+10**: Healthy/Rapid Appreciation
*   **+10**: High Affordability
*   Penalties are applied symmetrically.

### Housing Regime Engine
Maps the Strength Score into canonical environments:
*   `>= 90`: **Housing Boom**
*   `>= 75`: **Expansion**
*   `>= 55`: **Balanced**
*   `>= 40`: **Cooling**
*   `>= 25`: **Correction**
*   `< 25`: **Housing Recession**

---

## 3. Financial Stress & Cross-Department Validation

### Financial Stress Analyzer
Monitors the **Mortgage Spread** (30Y Mortgage Rate minus 10Y Treasury Yield).
*   Normally ~1.5% to 2.0%.
*   **Elevated**: `>= 2.5%` (Indicates MBS market stress or high prepayment risk premiums).
*   **Systemic**: `>= 3.5%` (Severe credit contraction).

### Cross-Department Validator
Housing is the first department to utilize the **CrossDepartmentValidator**.
If Housing identifies an "Expansion", it actively checks the `macro_retail_sales` and `macro_employment` contexts.
*   **Confluence**: Validated by a strong consumer. Confidence score increases.
*   **Conflict**: Contradicted by a weak consumer. Confidence score decreases heavily.
