import React from 'react';
import type { RegimeData } from '../types';

export const RegimeView: React.FC<{ data: RegimeData }> = ({ data }) => (
  <div className="view-stack">
    {/* Hero banner */}
    <div className="card" style={{ background: 'linear-gradient(135deg, #141414, #1b1b1b, #141414)', padding: 28 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 20 }}>
        <div>
          <div className="amber mono" style={{ fontSize: 10, fontWeight: 700, letterSpacing: 2, textTransform: 'uppercase', marginBottom: 6 }}>
            Primary Macro Regime State
          </div>
          <div className="white mono" style={{ fontSize: 30, fontWeight: 800, lineHeight: 1.1 }}>{data.economic_regime}</div>
          <div className="muted" style={{ fontSize: 12, marginTop: 8, maxWidth: 520 }}>{data.forecast_summary}</div>
        </div>

        <div style={{ display: 'flex', gap: 16 }}>
          <div className="card" style={{ textAlign: 'center', padding: '12px 20px', background: 'var(--bg-main)' }}>
            <div className="muted mono" style={{ fontSize: 9, fontWeight: 700, textTransform: 'uppercase', letterSpacing: 1 }}>Transition Risk</div>
            <div className="red mono" style={{ fontSize: 26, fontWeight: 800 }}>{data.transition_probability}%</div>
          </div>
          <div className="card" style={{ textAlign: 'center', padding: '12px 20px', background: 'var(--bg-main)' }}>
            <div className="muted mono" style={{ fontSize: 9, fontWeight: 700, textTransform: 'uppercase', letterSpacing: 1 }}>Historical Match</div>
            <div className="emerald mono" style={{ fontSize: 13, fontWeight: 700, marginTop: 4 }}>{data.historical_match}</div>
          </div>
        </div>
      </div>
    </div>

    {/* Sub-regime grid */}
    <div className="grid-4">
      <div className="card">
        <div className="card-label">Inflation Regime</div>
        <div className="card-value-med amber">{data.inflation_regime}</div>
      </div>
      <div className="card">
        <div className="card-label">Liquidity State</div>
        <div className="card-value-med blue">{data.liquidity_state}</div>
      </div>
      <div className="card">
        <div className="card-label">Monetary Policy</div>
        <div className="card-value-med emerald">{data.monetary_policy}</div>
      </div>
      <div className="card">
        <div className="card-label">Risk Appetite</div>
        <div className="card-value-med purple">{data.risk_appetite}</div>
      </div>
    </div>
  </div>
);
