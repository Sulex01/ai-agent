# Market Expectations Intelligence Engine - Reasoning & Methodology

The **Market Expectations Intelligence Engine** bridges the gap between raw macroeconomic reality and market interpretation. Positioning itself after economic departments and historical pattern matching but prior to regime classification, it determines how expectations, pricing, positioning, narratives, and surprise dynamics shape financial asset behavior.

---

## 1. Core Framework Modules

1. **Consensus Engine (`consensus_engine.py`)**: Computes forecast dispersion, mean vs median gaps, revisions, and consensus stability profiles.
2. **Surprise Engine (`surprise_engine.py`)**: Calculates Z-score standardized surprises and the 0-100 **Institutional Surprise Score**.
3. **Pricing Engine (`pricing_engine.py`)**: Evaluates asset-class pricing buffers and outputs the 0-100 **Mispricing Score**.
4. **Positioning Engine (`positioning_engine.py`)**: Identifies crowded long/short positions, position squeezes, and liquidation risks.
5. **Reaction Engine (`reaction_engine.py`)**: Predicts reaction speed, strength, persistence, and cross-asset confirmations.
6. **Expectation Drift Engine (`drift_engine.py`)**: Tracks pre-release sentiment drift across 24h, 1w, 1m, and 1q horizons.
7. **Narrative Engine (`narrative_engine.py`)**: Measures Narrative Confidence %, Momentum, and Fragility for dominant macro narratives (Soft Landing, Hard Landing, Disinflation, Inflation, AI Boom).
8. **Expectation State Machine (`expectation_state.py`)**: Governs transitions across 8 expectation states (`Building`, `Fully Priced`, `Overpriced`, `Underpriced`, `Breaking`, `Repricing`, `Capitulation`, `Normalization`).
9. **Expectation Divergence Engine (`divergence_engine.py`)**: Measures divergence between Market Pricing, Economic Reality, Central Bank Communication, and Historical Analogs.
10. **Alignment Engine (`alignment_engine.py`)**: Quantifies institutional signal agreement (0-100 score).
11. **Historical Expectation Engine (`historical_expectation_engine.py`)**: Matches expectation behavior against historical episodes (June 2022 CPI Beat, August 2011 Downgrade, January 1994 Mid-Cycle Adjustment).
12. **Confidence Engine (`confidence_engine.py`)**: Computes overall confidence and provides structured meta-explanations.
13. **Reasoning Engine (`reasoning_engine.py`)**: Builds directed `ReasoningGraph` objects for Mission Control visualization.

---

## 2. Output Contracts

The engine produces two complementary output contracts:
* `MarketExpectationReport`: Complete research report containing executive summaries, heat maps, state transitions, portfolio implications, and explainability graphs.
* `ExpectationDashboard`: High-level dashboard payload formatted for immediate Mission Control UI rendering.
