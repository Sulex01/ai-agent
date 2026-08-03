import React from 'react';
import type { ValidationData } from '../types';
import { Award } from 'lucide-react';

export const ValidationView: React.FC<{ data: ValidationData }> = ({ data }) => (
  <div className="view-stack">
    <div className="grid-3" style={{ gridTemplateColumns: 'repeat(6, 1fr)' }}>
      <div className="card" style={{ padding: 14 }}>
        <div className="card-label">Accuracy</div>
        <div className="card-value-med emerald">{data.accuracy_score}%</div>
      </div>
      <div className="card" style={{ padding: 14 }}>
        <div className="card-label">Win Rate</div>
        <div className="card-value-med blue">{data.win_rate_pct}%</div>
      </div>
      <div className="card" style={{ padding: 14 }}>
        <div className="card-label">Sharpe</div>
        <div className="card-value-med purple">{data.sharpe_ratio}</div>
      </div>
      <div className="card" style={{ padding: 14 }}>
        <div className="card-label">Max DD</div>
        <div className="card-value-med red">-{data.max_drawdown_pct}%</div>
      </div>
      <div className="card" style={{ padding: 14 }}>
        <div className="card-label">Calibration</div>
        <div className="card-value-med amber">{data.calibration_score}%</div>
      </div>
      <div className="card" style={{ padding: 14 }}>
        <div className="card-label">Grade</div>
        <div className="card-value-med emerald">A+</div>
      </div>
    </div>

    <div className="card view-stack" style={{ gap: 14 }}>
      <div className="section-title"><Award size={15} color="var(--accent-emerald)" /> Backtest & Shadow Portfolio Performance</div>
      <div className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'var(--bg-panel)', padding: 18 }}>
        <div>
          <div className="muted" style={{ fontSize: 11 }}>Simulated Outperformance PnL</div>
          <div className="card-value-large emerald" style={{ marginTop: 4 }}>+${data.pnl_simulated.toLocaleString()} USD</div>
        </div>
        <div style={{ textAlign: 'right' }}>
          <div className="muted" style={{ fontSize: 11 }}>Shadow Portfolio Status</div>
          <div className="white mono" style={{ fontSize: 12, fontWeight: 700, marginTop: 4 }}>{data.shadow_portfolio_status}</div>
        </div>
      </div>
    </div>
  </div>
);
