# Monetary Policy Framework Specification

This document details the theoretical and structural foundations of central banking policy modeled within FIOS.

---

## 1. Core Principles

### 1.1 Neutral Rate ($r^*$)
The neutral rate of interest ($r^*$) is the theoretical real interest rate that supports the economy at full employment and maximum output while keeping inflation constant.
* **Policy Rate > Neutral Rate ($r > r^*$)**: Restrictive monetary policy (cools growth & inflation).
* **Policy Rate < Neutral Rate ($r < r^*$)**: Accommodative monetary policy (stimulates growth & inflation).

### 1.2 Taylor Rule Reference
Monetary policy rules evaluate target policy rates via:
$$i = r^* + \pi + 0.5(\pi - \pi^*) + 0.5(y - y^*)$$
where $\pi$ is inflation, $\pi^*$ is target inflation (2%), and $(y - y^*)$ is the output gap.

---

## 2. Multi-Central Bank Extensibility Architecture

The FIOS Central Bank Intelligence Department architecture supports global central bank expansion:

| Central Bank | Primary Mandate | Inflation Target | Key Benchmark Rate |
| :--- | :--- | :--- | :--- |
| **Federal Reserve (Fed)** | Dual Mandate (Prices & Jobs) | 2.0% PCE | Federal Funds Rate |
| **European Central Bank (ECB)** | Single Mandate (Price Stability) | 2.0% HICP | Deposit Facility Rate |
| **Bank of England (BoE)** | Price Stability | 2.0% CPI | Bank Rate |
| **Bank of Japan (BoJ)** | Price Stability + Yield Control | 2.0% CPI | Uncollateralized Overnight Call Rate |
