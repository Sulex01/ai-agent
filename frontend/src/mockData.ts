import type {
  ExecutiveData,
  MacroData,
  ExpectationsData,
  RegimeData,
  CrossAssetData,
  DecisionData,
  CalendarData,
  ValidationData,
  PortfolioData,
  ResearchData,
} from './types';

export const initialExecutiveData: ExecutiveData = {
  current_regime: 'Late Expansion / Inflation Shock',
  institutional_bias: 'Bullish USD / Defensive Equities',
  confidence_pct: 91,
  conviction_pct: 88,
  market_health_score: 82,
  top_risks: [
    'Inflation Reacceleration > 4.2% YoY',
    'Yield Curve Inversion Spread Dislocation',
    'Commercial Real Estate Refinancing Pressure',
  ],
  top_opportunities: [
    'Short 2Y US Treasury Futures',
    'Overweight High-Quality Defensive Dividend Factors',
    'Long Energy (XLE) & Cash Equivalents',
  ],
  recommended_actions: [
    'Scale into defensive liquidity buffer',
    'Hedge downside tail risk via S&P 500 put spreads',
    'Maintain 15% liquid cash reserves in T-Bills',
  ],
  portfolio_summary: {
    'USD Cash & T-Bills': 20,
    Equities: 40,
    Bonds: 25,
    Commodities: 15,
  },
  macro_scorecard: {
    Inflation: 92,
    Employment: 85,
    GDP: 68,
    PMI: 54,
  },
};

export const initialMacroData: MacroData = {
  overall_macro_score: 78.4,
  departments: [
    {
      department_name: 'Inflation',
      current_state: 'Elevated Sticky Inflation',
      bias: 'BEARISH BONDS',
      confidence: 92,
      trend: 'ACCELERATING',
      risk: 'High Upside Surprise',
      evidence: ['Core PCE YoY at 3.4%', 'Supercore Services inflation persistent'],
    },
    {
      department_name: 'Employment',
      current_state: 'Tight Labor Market',
      bias: 'HAWKISH FED',
      confidence: 88,
      trend: 'STABLE',
      risk: 'Wage Growth Spiral',
      evidence: ['Non-farm payrolls +215k', 'Unemployment rate at 3.7%'],
    },
    {
      department_name: 'GDP',
      current_state: 'Above-Trend Growth',
      bias: 'BULLISH USD',
      confidence: 81,
      trend: 'EXPANDING',
      risk: 'Soft Landing Mispricing',
      evidence: ['Q2 GDP estimate 2.6%', 'Consumer spending resilient'],
    },
    {
      department_name: 'PMI',
      current_state: 'Manufacturing Recovery',
      bias: 'NEUTRAL / ACCUMULATE',
      confidence: 76,
      trend: 'REBOUNDING',
      risk: 'Supply Chain Bottlenecks',
      evidence: ['ISM Manufacturing at 50.8', 'New orders index rising'],
    },
    {
      department_name: 'Retail Sales',
      current_state: 'Moderate Consumption',
      bias: 'NEUTRAL',
      confidence: 79,
      trend: 'STABLE',
      risk: 'Consumer Credit Exhaustion',
      evidence: ['Control group retail sales +0.4%', 'Auto sales robust'],
    },
    {
      department_name: 'Housing',
      current_state: 'Cooling Activity',
      bias: 'BEARISH REITS',
      confidence: 84,
      trend: 'DECELERATING',
      risk: 'Mortgage Rate Lock-in',
      evidence: ['Existing home sales down 1.8%', '30Y mortgage rate at 6.9%'],
    },
    {
      department_name: 'Central Bank',
      current_state: 'Restrictive Stance',
      bias: 'HAWKISH',
      confidence: 95,
      trend: 'HIGHER FOR LONGER',
      risk: 'Policy Overshoot',
      evidence: ['Fed Funds target 5.25%-5.50%', 'Quantitative Tightening $95B/mo'],
    },
  ],
};

export const initialExpectationsData: ExpectationsData = {
  consensus_summary: 'Market pricing 25bps Fed hike with 78% probability in Q3.',
  surprise_score: 84,
  pricing_state: 'Fully Priced Hawkish Pivot',
  mispricing_score: 36,
  positioning_bias: 'Crowded Long USD / Short Duration',
  alignment_summary: 'Rates market fully aligned with Fed dot plot guidance.',
  heatmap_data: {
    'CPI Surprise': 88,
    'NFP Surprise': 74,
    'PMI Surprise': 52,
    'Retail Surprise': 61,
  },
};

export const initialRegimeData: RegimeData = {
  economic_regime: 'Late Expansion',
  inflation_regime: 'Sticky Inflation Shock',
  liquidity_state: 'Quantitative Tightening (QT)',
  monetary_policy: 'Hawkish Restrictive',
  risk_appetite: 'Defensive Rotation',
  transition_probability: 18,
  forecast_summary: 'Current regime expected to persist through next 2 FOMC cycles.',
  historical_match: '1994 Tightening / 2022 Inflation Shock',
};

export const initialCrossAssetData: CrossAssetData = {
  currencies_bias: 'USD Bullish / EUR Bearish / JPY Weak',
  treasuries_bias: 'Bearish (2Y Yield Up)',
  commodities_bias: 'Gold Bearish / Oil Neutral',
  equities_bias: 'Growth Bearish / Value & Energy Bullish',
  sector_rotation_theme: 'Defensive Value & Energy Outperforming',
  volatility_state: 'Elevated (VIX ~19.5)',
  liquidity_state: 'Tightening',
  capital_flow_state: 'Risk-Off Cash Accumulation',
  cross_asset_score: 82,
};

export const initialDecisionData: DecisionData = {
  institutional_bias: 'Bullish USD / Short Duration / Defensive Rotation',
  conviction_pct: 88,
  confidence_pct: 91,
  execution_signal: 'SCALE_IN_DEFENSIVE_POSITIONING',
  capital_allocation: {
    Aggressive: 10,
    Moderate: 35,
    Defensive: 55,
  },
  portfolio_tilt: 'Overweight USD / Short Duration / Long Energy & Utilities',
  recommended_trades: [
    'Long USD/EUR spot',
    'Short 2Y US Treasury Futures (TU)',
    'Long Energy Sector ETF (XLE)',
    'Short High-Beta Tech ETF (ARKK)',
  ],
  invalidation_conditions: [
    'Core CPI YoY decelerates below 2.5%',
    'Unemployment rate jumps above 4.5%',
  ],
  reasoning_chain: 'Inflation Trigger → Fed Rate Hike → Yield Inversion → Long USD & Cash',
};

export const initialCalendarData: CalendarData = {
  upcoming_events_count: 14,
  critical_events_count: 3,
  week_volatility_type: 'High Risk Release Week',
  active_conflicts_count: 1,
  recommendation: 'Reduce speculative leverage 24h prior to CPI release.',
};

export const initialValidationData: ValidationData = {
  accuracy_score: 91,
  calibration_score: 96,
  pnl_simulated: 2480000,
  win_rate_pct: 72,
  sharpe_ratio: 2.4,
  max_drawdown_pct: 4.3,
  shadow_portfolio_status: 'Outperforming S&P 500 by +420 bps YTD',
};

export const initialPortfolioData: PortfolioData = {
  allocations: {
    'USD Cash & T-Bills': 20,
    'Short-Term Treasuries': 25,
    'Defensive Equities': 30,
    'Energy & Commodities': 15,
    'Gold / Tail Hedges': 10,
  },
  risk_budget_pct: 18,
  sector_exposures: {
    Energy: 18,
    Financials: 15,
    Healthcare: 12,
    Utilities: 10,
    Technology: 8,
  },
  currency_exposures: {
    USD: 78,
    EUR: 10,
    JPY: 7,
    CHF: 5,
  },
  duration_years: 2.1,
  expected_return_pct: 12.4,
};

export const initialResearchData: ResearchData = {
  morning_brief: 'Inflation momentum remains persistent. Yield curve flattening pressure continues ahead of CPI.',
  executive_brief: 'Institutional Directive: Maintain defensive liquidity. Overweight short-duration T-Bills and USD spot.',
  weekly_outlook: 'Key focus on CPI and NFP releases. Expect elevated cross-asset volatility across rates and FX.',
  monthly_outlook: 'Macro regime firmly in Late Expansion / Inflation Shock. Federal Reserve policy rate held at peak levels.',
  available_reports: [
    'FIOS_Executive_Intelligence_Brief_2026.pdf',
    'Cross_Asset_Transmission_Report.pdf',
    'Macro_Regime_Transition_Matrix.pdf',
    'Institutional_Validation_Scorecard.pdf',
  ],
};
