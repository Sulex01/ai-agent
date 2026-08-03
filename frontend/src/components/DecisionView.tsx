import React from 'react';
import type { DecisionData } from '../types';
import { Zap, ShieldAlert, GitCommit } from 'lucide-react';

export const DecisionView: React.FC<{ data: DecisionData }> = ({ data }) => (
  <div className="view-stack">
    <div className="grid-3">
      <div className="card">
        <div className="card-label">Execution Signal</div>
        <div className="card-value-med emerald">{data.execution_signal}</div>
      </div>
      <div className="card">
        <div className="card-label">Conviction Profile</div>
        <div className="card-value-large blue">{data.conviction_pct}%</div>
      </div>
      <div className="card">
        <div className="card-label">Portfolio Tilt</div>
        <div className="card-value-sm purple">{data.portfolio_tilt}</div>
      </div>
    </div>

    <div className="grid-2">
      <div className="card view-stack" style={{ gap: 12 }}>
        <div className="section-title"><Zap size={15} color="var(--accent-emerald)" /> Recommended Trade Lifecycles</div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
          {data.recommended_trades.map((trd, i) => (
            <div key={i} className="list-item" style={{ justifyContent: 'space-between' }}>
              <span>{trd}</span>
              <span className="tag tag-emerald">ACTIVE</span>
            </div>
          ))}
        </div>
      </div>

      <div className="card view-stack" style={{ gap: 12 }}>
        <div className="section-title"><ShieldAlert size={15} color="var(--accent-red)" /> Invalidation Conditions</div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
          {data.invalidation_conditions.map((inv, i) => (
            <div key={i} className="list-item list-item-risk">{inv}</div>
          ))}
        </div>

        <div style={{ marginTop: 8 }}>
          <div className="section-title" style={{ fontSize: 11 }}><GitCommit size={13} color="var(--accent-blue)" /> Reasoning Chain</div>
          <div className="card blue mono" style={{ padding: 12, fontSize: 12, marginTop: 8, background: 'var(--bg-main)' }}>
            {data.reasoning_chain}
          </div>
        </div>
      </div>
    </div>
  </div>
);
