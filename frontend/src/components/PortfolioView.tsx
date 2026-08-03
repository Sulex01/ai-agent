import React from 'react';
import type { PortfolioData } from '../types';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip } from 'recharts';

export const PortfolioView: React.FC<{ data: PortfolioData }> = ({ data }) => {
  const sectorData = Object.entries(data.sector_exposures).map(([name, val]) => ({
    name,
    exposure: val,
  }));

  return (
    <div className="view-stack">
      <div className="grid-4">
        <div className="card">
          <div className="card-label">Risk Budget Utilized</div>
          <div className="card-value-large amber">{data.risk_budget_pct}%</div>
        </div>

        <div className="card">
          <div className="card-label">Portfolio Duration</div>
          <div className="card-value-large blue">{data.duration_years} Years</div>
        </div>

        <div className="card">
          <div className="card-label">Expected Return</div>
          <div className="card-value-large emerald">+{data.expected_return_pct}%</div>
        </div>

        <div className="card">
          <div className="card-label">Base Currency</div>
          <div className="card-value-large purple">USD (78%)</div>
        </div>
      </div>

      <div className="grid-2">
        <div className="card view-stack" style={{ gap: 14 }}>
          <div className="section-title">Asset Class Allocations</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            {Object.entries(data.allocations).map(([asset, pct]) => (
              <div key={asset} style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12 }}>
                  <span className="muted">{asset}</span>
                  <span className="white mono" style={{ fontWeight: 700 }}>{pct}%</span>
                </div>
                <div className="progress-bar">
                  <div className="progress-fill" style={{ width: `${pct}%`, background: 'var(--accent-emerald)' }} />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="card view-stack" style={{ gap: 14 }}>
          <div className="section-title">Sector Exposure Breakdown</div>
          <div style={{ height: 220 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={sectorData}>
                <XAxis dataKey="name" tick={{ fill: 'var(--text-muted)', fontSize: 10 }} />
                <YAxis tick={{ fill: 'var(--text-muted)', fontSize: 10 }} />
                <Tooltip contentStyle={{ background: '#1b1b1b', border: '1px solid #2c2c2c', color: '#fff', fontSize: 12 }} />
                <Bar dataKey="exposure" fill="var(--accent-blue)" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};
