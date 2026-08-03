import React from 'react';
import type { ExpectationsData } from '../types';
import { Target, Flame } from 'lucide-react';

export const ExpectationsView: React.FC<{ data: ExpectationsData }> = ({ data }) => (
  <div className="view-stack">
    <div className="grid-4">
      <div className="card">
        <div className="card-label">Surprise Score</div>
        <div className="card-value-large amber">{data.surprise_score}<span style={{ fontSize: 14 }}>/100</span></div>
        <div className="card-sub muted">Positive Macro Divergence</div>
      </div>
      <div className="card">
        <div className="card-label">Pricing State</div>
        <div className="card-value-med emerald">{data.pricing_state}</div>
        <div className="card-sub muted">Rates & Swaps Aligned</div>
      </div>
      <div className="card">
        <div className="card-label">Mispricing Score</div>
        <div className="card-value-large blue">{data.mispricing_score}<span style={{ fontSize: 14 }}>/100</span></div>
        <div className="card-sub muted">Low Arbitrage Gap</div>
      </div>
      <div className="card">
        <div className="card-label">Positioning Bias</div>
        <div className="card-value-med purple">{data.positioning_bias}</div>
        <div className="card-sub muted">Institutional Flow Direction</div>
      </div>
    </div>

    <div className="grid-2">
      <div className="card view-stack" style={{ gap: 14 }}>
        <div className="section-title"><Target size={15} color="var(--accent-emerald)" /> Consensus & Alignment</div>
        <div className="list-item">{data.consensus_summary}</div>
        <div className="list-item" style={{ color: 'var(--text-muted)' }}><strong className="white" style={{ marginRight: 6 }}>Alignment:</strong> {data.alignment_summary}</div>
      </div>

      <div className="card view-stack" style={{ gap: 14 }}>
        <div className="section-title"><Flame size={15} color="var(--accent-amber)" /> Surprise Heatmap</div>
        <div className="grid-2" style={{ gap: 10 }}>
          {Object.entries(data.heatmap_data).map(([key, val]) => (
            <div key={key} className="card" style={{ padding: 12, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span className="muted" style={{ fontSize: 11, fontWeight: 500 }}>{key}</span>
              <span className="amber mono" style={{ fontSize: 14, fontWeight: 700 }}>{val}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  </div>
);
