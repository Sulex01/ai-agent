import React from 'react';
import { PortfolioData } from '../types';
import { PieChart, Shield, DollarSign } from 'lucide-react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip } from 'recharts';

interface Props {
  data: PortfolioData;
}

export const PortfolioView: React.FC<Props> = ({ data }) => {
  const sectorData = Object.entries(data.sector_exposures).map(([name, val]) => ({
    name,
    exposure: val,
  }));

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Risk Budget Utilized</div>
          <div className="text-2xl font-bold text-amber-400 mono">{data.risk_budget_pct}%</div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Portfolio Duration</div>
          <div className="text-2xl font-bold text-blue-400 mono">{data.duration_years} Years</div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Expected Annual Return</div>
          <div className="text-2xl font-bold text-emerald-400 mono">+{data.expected_return_pct}%</div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Base Currency</div>
          <div className="text-2xl font-bold text-purple-400 mono">USD (78%)</div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="panel-card p-5">
          <div className="text-sm font-semibold text-white mb-4">Asset Class Allocations</div>
          <div className="space-y-3">
            {Object.entries(data.allocations).map(([asset, pct]) => (
              <div key={asset} className="space-y-1">
                <div className="flex justify-between text-xs">
                  <span className="text-[#8b949e]">{asset}</span>
                  <span className="text-white font-bold mono">{pct}%</span>
                </div>
                <div className="w-full bg-[#0a0a0a] h-1.5 rounded-full overflow-hidden border border-[#2c2c2c]">
                  <div className="bg-emerald-500 h-full" style={{ width: `${pct}%` }} />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="panel-card p-5">
          <div className="text-sm font-semibold text-white mb-4">Sector Exposure Breakdown</div>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={sectorData}>
                <XAxis dataKey="name" tick={{ fill: '#8b949e', fontSize: 10 }} />
                <YAxis tick={{ fill: '#8b949e', fontSize: 10 }} />
                <Tooltip contentStyle={{ background: '#1b1b1b', borderColor: '#2c2c2c', color: '#fff' }} />
                <Bar dataKey="exposure" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};
