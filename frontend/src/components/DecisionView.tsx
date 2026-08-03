import React from 'react';
import { DecisionData } from '../types';
import { Zap, ShieldAlert, GitCommit, Check } from 'lucide-react';

interface Props {
  data: DecisionData;
}

export const DecisionView: React.FC<Props> = ({ data }) => {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Execution Signal</div>
          <div className="text-base font-bold text-emerald-400 mono">{data.execution_signal}</div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Conviction Profile</div>
          <div className="text-2xl font-bold text-blue-400 mono">{data.conviction_pct}%</div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Portfolio Tilt</div>
          <div className="text-xs font-bold text-purple-400 mono">{data.portfolio_tilt}</div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="panel-card p-5 space-y-4">
          <div className="flex items-center gap-2 text-sm font-semibold text-white">
            <Zap className="w-4 h-4 text-emerald-400" />
            <span>Recommended Trade Lifecycles</span>
          </div>

          <div className="space-y-2.5">
            {data.recommended_trades.map((trd, idx) => (
              <div key={idx} className="p-3 bg-[#141414] border border-[#2c2c2c] rounded-md flex items-center justify-between">
                <span className="text-xs text-white font-medium">{trd}</span>
                <span className="text-[10px] bg-emerald-950/50 text-emerald-400 border border-emerald-800/40 px-2 py-0.5 rounded mono">
                  ACTIVE SIGNAL
                </span>
              </div>
            ))}
          </div>
        </div>

        <div className="panel-card p-5 space-y-4">
          <div className="flex items-center gap-2 text-sm font-semibold text-white">
            <ShieldAlert className="w-4 h-4 text-red-400" />
            <span>Invalidation Conditions</span>
          </div>

          <div className="space-y-2.5">
            {data.invalidation_conditions.map((inv, idx) => (
              <div key={idx} className="p-3 bg-red-950/20 border border-red-900/30 rounded-md text-xs text-red-300">
                {inv}
              </div>
            ))}
          </div>

          <div className="pt-2">
            <div className="flex items-center gap-2 text-xs font-semibold text-[#8b949e] mb-2">
              <GitCommit className="w-3.5 h-3.5 text-blue-400" />
              <span>Reasoning Graph Chain</span>
            </div>
            <div className="p-3 bg-[#0a0a0a] border border-[#2c2c2c] rounded-md text-xs font-mono text-blue-400">
              {data.reasoning_chain}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
