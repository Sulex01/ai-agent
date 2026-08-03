export type NavView =
  | 'executive'
  | 'macro'
  | 'expectations'
  | 'regime'
  | 'cross_asset'
  | 'decision'
  | 'calendar'
  | 'portfolio'
  | 'validation'
  | 'research';

export interface ExecutiveData {
  current_regime: string;
  institutional_bias: string;
  confidence_pct: number;
  conviction_pct: number;
  market_health_score: number;
  top_risks: string[];
  top_opportunities: string[];
  recommended_actions: string[];
  portfolio_summary: Record<string, number>;
  macro_scorecard: Record<string, number>;
}

export interface DepartmentState {
  department_name: string;
  current_state: string;
  bias: string;
  confidence: number;
  trend: string;
  risk: string;
  evidence: string[];
}

export interface MacroData {
  departments: DepartmentState[];
  overall_macro_score: number;
}

export interface ExpectationsData {
  consensus_summary: string;
  surprise_score: number;
  pricing_state: string;
  mispricing_score: number;
  positioning_bias: string;
  alignment_summary: string;
  heatmap_data: Record<string, number>;
}

export interface RegimeData {
  economic_regime: string;
  inflation_regime: string;
  liquidity_state: string;
  monetary_policy: string;
  risk_appetite: string;
  transition_probability: number;
  forecast_summary: string;
  historical_match: string;
}

export interface CrossAssetData {
  currencies_bias: string;
  treasuries_bias: string;
  commodities_bias: string;
  equities_bias: string;
  sector_rotation_theme: string;
  volatility_state: string;
  liquidity_state: string;
  capital_flow_state: string;
  cross_asset_score: number;
}

export interface DecisionData {
  institutional_bias: string;
  conviction_pct: number;
  confidence_pct: number;
  execution_signal: string;
  capital_allocation: Record<string, number>;
  portfolio_tilt: string;
  recommended_trades: string[];
  invalidation_conditions: string[];
  reasoning_chain: string;
}

export interface CalendarData {
  upcoming_events_count: number;
  critical_events_count: number;
  week_volatility_type: string;
  active_conflicts_count: number;
  recommendation: string;
}

export interface ValidationData {
  accuracy_score: number;
  calibration_score: number;
  pnl_simulated: number;
  win_rate_pct: number;
  sharpe_ratio: number;
  max_drawdown_pct: number;
  shadow_portfolio_status: string;
}

export interface PortfolioData {
  allocations: Record<string, number>;
  risk_budget_pct: number;
  sector_exposures: Record<string, number>;
  currency_exposures: Record<string, number>;
  duration_years: number;
  expected_return_pct: number;
}

export interface ResearchData {
  morning_brief: string;
  executive_brief: string;
  weekly_outlook: string;
  monthly_outlook: string;
  available_reports: string[];
}
