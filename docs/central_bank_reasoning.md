# Central Bank Intelligence Reasoning Specification

This document details the decision rules, scoring metrics, policy path simulation, and cross-asset logic implemented in the **Central Bank Department** (`CentralBankDepartment`).

---

## 1. Overview & Architecture

The Central Bank Department acts as the top-level monetary policy research division. It synthesizes intelligence outputs from **Inflation**, **Employment**, **Growth**, and **Financial Conditions** to model the central bank's policy reaction function.

---

## 2. Core Reaction Function & Analyzers

### 2.1 Deterministic Reaction Function Score (0-100)
Calculated via weighted input pressures:
* **Inflation Pressure** (40% weight)
* **Employment Pressure** (30% weight)
* **Growth Pressure** (15% weight)
* **Financial Stability Stress** (15% inverted weight)

| Score Band | Category | Monetary Policy Implication |
| :--- | :--- | :--- |
| **80 – 100** | Very Hawkish | Active Rate Hikes / Quantitative Tightening |
| **60 – 79** | Hawkish | Restrictive Hold / Hawkish Forward Guidance |
| **40 – 59** | Neutral | Data-Dependent Hold |
| **20 – 39** | Dovish | Easing Bias / Rate Cut Consideration |
| **0 – 19** | Very Dovish | Active Rate Cuts / Quantitative Easing |

### 2.2 Policy Constraint Analyzer
Identifies binding constraints that limit central bank actions:
* **Banking Stress / Liquidity Risk**: Prevents rate hikes despite elevated inflation.
* **Credit Tightening**: Accelerates policy transmission without rate adjustments.

### 2.3 Dot Plot Simulator
Generates deterministic 4-horizon policy paths (Current, Next Meeting, 3M, 6M, 12M):
* **Median Path**: Core projection based on reaction function.
* **Upper & Lower Bands**: ±25 bps confidence corridor.

### 2.4 Voting Committee Model (FOMC Simulation)
Calculates voter balance across **Hawks**, **Doves**, and **Neutrals** to estimate committee voting consensus.

### 2.5 Policy Transmission Mechanism
Traces propagation from rate announcements down to inflation targets:
* `Policy Rate Adjustment -> Cost of Capital -> Bank Lending & Credit Spreads -> Consumer Spending & Housing -> Labor Market Normalization -> Inflation Target`

---

## 3. Cross-Asset Impact Logic

| Asset | Hawkish Stance | Dovish Stance |
| :--- | :--- | :--- |
| **USD Index** | Bullish (Yield Advantage) | Bearish |
| **EURUSD / GBPUSD** | Bearish | Bullish |
| **USDJPY** | Bullish (Widening Spread vs BoJ) | Bearish |
| **US 2Y / 10Y / 30Y** | Yields Rise | Yields Fall |
| **Gold & Silver** | Bearish (Higher Real Rates) | Bullish |
| **Crude Oil** | Bearish (Demand Destruction Risk) | Bullish |
| **S&P 500 / NASDAQ** | Bearish (Valuation Compression) | Bullish (Lower Discount Rate) |
| **Russell 2000** | Bearish (Refinancing Stress) | Bullish |
