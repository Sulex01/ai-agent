import React from 'react';
import { ExecutiveData } from '../types';
import { ShieldAlert, Zap, Activity, ArrowUpRight, CheckCircle2, PieChart } from 'lucide-react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip } from 'recharts';

interface Props {
  data: ExecutiveData;
}

export const ExecutiveView: React.FC<Props> = ({ data }) => {
  const chartData = Object.entries(data.portfolio_summary).map(([name, val]) => ({
    name,
    allocation: val,
  }));

  return (
    <div className="space-y-6">
      {/* Top Banner Metric Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Current Market Regime</div>
          <div className="text-lg font-bold text-amber-400 mono">{data.current_regime}</div>
          <div className="mt-2 flex items-center gap-2 text-xs text-[#8b949e]">
            <span className="w-2 h-2 rounded-full bg-amber-400"></span>
            <span>Historical Match: 2022 Shock</span>
          </div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Institutional Bias</div>
          <div className="text-lg font-bold text-emerald-400 mono">{data.institutional_bias}</div>
          <div className="mt-2 flex items-center gap-2 text-xs text-[#8b949e]">
            <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
            <span>Conviction: {data.conviction_pct}%</span>
          </div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">System Confidence</div>
          <div className="text-2xl font-bold text-blue-400 mono">{data.confidence_pct}%</div>
          <div className="w-full bg-[#0a0a0a] h-1.5 rounded-full mt-2 overflow-hidden border border-[#2c2c2c]">
            <div className="bg-blue-500 h-full rounded-full" style={{ width: `${data.confidence_pct}%` }} />
          </div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Market Health Index</div>
          <div className="text-2xl font-bold text-purple-400 mono">{data.market_health_score}/100</div>
          <div className="w-full bg-[#0a0a0a] h-1.5 rounded-full mt-2 overflow-hidden border border-[#2c2c2c]">
            <div className="bg-purple-500 h-full rounded-full" style={{ width: `${data.market_health_score}%` }} />
          </div>
        </div>
      </div>

      {/* Main Grid Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Recommended Actions & Opportunities */}
        <div className="lg:col-span-2 space-y-6">
          <div className="panel-card p-5">
            <div className="flex items-center gap-2 text-sm font-semibold text-white mb-4">
              <Zap className="w-4 h-4 text-emerald-400" />
              <span>Recommended Directives</span>
            </div>

            <div className="space-y-3">
              {data.recommended_actions.map((act, idx) => (
                <div key={idx} className="flex items-start gap-3 p-3 bg-[#141414] border border-[#2c2c2c] rounded-md">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                  <div className="text-xs font-medium text-white">{act}</div>
                </div>
              ))}
            </div>
          </div>

          {/* Top Opportunities */}
          <div className="panel-card p-5">
            <div className="flex items-center gap-2 text-sm font-semibold text-white mb-4">
              <ArrowUpRight className="w-4 h-4 text-blue-400" />
              <span>Top Alpha Opportunities</span>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              {data.top_opportunities.map((opp, idx) => (
                <div key={idx} className="p-3 bg-[#141414] border border-[#2c2c2c] rounded-md">
                  <div className="text-xs font-semibold text-blue-400 mb-1">Opportunity #{idx + 1}</div>
                  <div className="text-xs text-[#8b949e]">{opp}</div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Right Side: Risks & Portfolio Summary */}
        <div className="space-y-6">
          {/* Top Risks */}
          <div className="panel-card p-5">
            <div className="flex items-center gap-2 text-sm font-semibold text-white mb-4">
              <ShieldAlert className="w-4 h-4 text-red-400" />
              <span>Top Identified Risks</span>
            </div>
            <div className="space-y-2.5">
              {data.top_risks.map((risk, idx) => (
                <div key={idx} className="p-2.5 bg-red-950/20 border border-red-900/30 rounded-md text-xs text-red-300 font-medium">
                  {risk}
                </div>
              ))}
            </div>
          </div>

          {/* Asset Allocation Chart */}
          <div className="panel-card p-5">
            <div className="flex items-center gap-2 text-sm font-semibold text-white mb-4">
              <PieChart className="w-4 h-4 text-purple-400" />
              <span>Target Asset Allocation</span>
            </div>
            <div className="h-44">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} layout="vertical">
                  <XAxis type="number" hide />
                  <YAxis dataKey="name" type="category" tick={{ fill: '#8b949e', fontSize: 10 }} width={120} />
                  <Tooltip contentStyle={{ background: '#1b1b1b', borderColor: '#2c2c2c', color: '#fff' }} />
                  <Bar dataKey="allocation" fill="#10b981" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
