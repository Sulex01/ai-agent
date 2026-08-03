import React from 'react';
import type { ExecutiveData } from '../types';
import { ShieldAlert, Zap, ArrowUpRight, CheckCircle2, PieChart } from 'lucide-react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip } from 'recharts';

export const ExecutiveView: React.FC<{ data: ExecutiveData }> = ({ data }) => {
  const chartData = Object.entries(data.portfolio_summary).map(([name, val]) => ({ name, allocation: val }));

  return (
    <div className="view-stack">
      {/* KPI Row */}
      <div className="grid-4">
        <div className="card">
          <div className="card-label">Market Regime</div>
          <div className="card-value-med amber">{data.current_regime}</div>
          <div className="card-sub muted">Historical: 2022 Inflation Shock</div>
        </div>
        <div className="card">
          <div className="card-label">Institutional Bias</div>
          <div className="card-value-med emerald">{data.institutional_bias}</div>
          <div className="card-sub muted">Conviction: <span className="emerald mono">{data.conviction_pct}%</span></div>
        </div>
        <div className="card">
          <div className="card-label">System Confidence</div>
          <div className="card-value-large blue">{data.confidence_pct}%</div>
          <div className="progress-bar"><div className="progress-fill" style={{ width: `${data.confidence_pct}%`, background: 'var(--accent-blue)' }} /></div>
        </div>
        <div className="card">
          <div className="card-label">Market Health Index</div>
          <div className="card-value-large purple">{data.market_health_score}<span style={{ fontSize: 14 }}>/100</span></div>
          <div className="progress-bar"><div className="progress-fill" style={{ width: `${data.market_health_score}%`, background: 'var(--accent-purple)' }} /></div>
        </div>
      </div>

      {/* Main grid */}
      <div className="grid-2-1">
        {/* Left */}
        <div className="view-stack">
          <div className="card">
            <div className="section-header">
              <div className="section-title"><Zap size={15} color="var(--accent-emerald)" /> Recommended Directives</div>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              {data.recommended_actions.map((a, i) => (
                <div key={i} className="list-item">
                  <CheckCircle2 size={14} color="var(--accent-emerald)" style={{ flexShrink: 0, marginTop: 1 }} />
                  <span>{a}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="card">
            <div className="section-header">
              <div className="section-title"><ArrowUpRight size={15} color="var(--accent-blue)" /> Top Alpha Opportunities</div>
            </div>
            <div className="grid-3" style={{ gap: 10 }}>
              {data.top_opportunities.map((o, i) => (
                <div key={i} className="card" style={{ padding: 12 }}>
                  <div style={{ fontSize: 10, fontWeight: 700, color: 'var(--accent-blue)', marginBottom: 4, fontFamily: 'JetBrains Mono' }}>#{i + 1}</div>
                  <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>{o}</div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Right */}
        <div className="view-stack">
          <div className="card">
            <div className="section-header">
              <div className="section-title"><ShieldAlert size={15} color="var(--accent-red)" /> Top Risks</div>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              {data.top_risks.map((r, i) => (
                <div key={i} className="list-item list-item-risk">{r}</div>
              ))}
            </div>
          </div>

          <div className="card">
            <div className="section-header">
              <div className="section-title"><PieChart size={15} color="var(--accent-purple)" /> Target Allocation</div>
            </div>
            <div style={{ height: 160 }}>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} layout="vertical">
                  <XAxis type="number" hide />
                  <YAxis dataKey="name" type="category" tick={{ fill: 'var(--text-muted)', fontSize: 10 }} width={130} />
                  <Tooltip contentStyle={{ background: '#1b1b1b', border: '1px solid #2c2c2c', color: '#fff', fontSize: 12 }} />
                  <Bar dataKey="allocation" fill="var(--accent-emerald)" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
