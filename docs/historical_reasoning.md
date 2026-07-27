# Historical Pattern Intelligence Engine

This document outlines the institutional memory and historical pattern recognition engine used by FIOS to provide historical context to all macroeconomic analysis. 

## 1. The Historical Knowledge Store
The engine queries the `HistoricalKnowledgeStore`, which is a database of highly structured past events. Each event contains:
- The exact **Macro Environment** at the time (inflation trend, policy stance, market regime).
- The **Historical Lesson** (what happened, why, and the key takeaway).
- The **Institutional Playbook** (how professionals positioned themselves: duration stance, equity style, key trades).
- The **Asset Reactions** (percentage changes over specific horizons).

## 2. Macro Environment Comparison & Similarity
Rather than simply comparing "CPI vs CPI", the `HistoricalAnalogEngine` evaluates the *complete macroeconomic environment*. It calculates a weighted match quality score:
- **Policy Stance** (Weight: 2.0)
- **Inflation Trend** (Weight: 1.5)
- **Yield Structure** (Weight: 1.5)
- **Employment, GDP, Regime, Sentiment, Dollar** (Weight: 1.0 each)

Exact matches receive full weight. Partial matches (e.g. `HAWKISH` vs `GRADUAL_HIKING`) receive 50% weight. 

## 3. Divergence Detection
Differences matter more than similarities. The Matcher explicitly flags any factor in the current environment that differs from the historical analog, documenting its potential impact on outcome confidence.

## 4. Analog Categorization
Matches are ranked by match quality and categorized into:
- **Primary Analog**: The single closest historical match (Match Quality >= 70%).
- **Supporting Analogs**: Directionally aligned analogs (Match Quality >= 50%).
- **Contradictory Analogs**: Weak matches used to provide alternate viewpoints.

## 5. Confidence Adjustment
Historical confidence is split into two distinct concepts:
1. **Historical Match Quality**: How closely today resembles the past.
2. **Outcome Confidence**: A blended score determining how much we should trust the historical asset reaction.
   - Formula: `(Match Quality * 40%) + (Outcome Consistency * 40%) + (Sample Size Factor * 20%)`
   - *Outcome Consistency* is the percentage of analogs that saw the *same directional move* in the target asset (e.g. 8 of 10 times, the USD rose).

## 6. Historical Lessons & Institutional Playbook
Every Historical Intelligence Report surfaces the `HistoricalLesson` and `InstitutionalPlaybook` of the `Primary Analog`. This explicitly tells the AI (and the human executive) not just what data was printed, but what institutional investors did in response (e.g. "Short Duration, Long Energy").

## 7. Timeline Generation
The engine pieces together a chronological narrative of all matched analogs, explaining what happened at each point in time and contrasting it with today's explicit divergences.
