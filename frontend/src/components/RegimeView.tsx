import React from 'react';
import { RegimeData } from '../types';
import { Sliders, Shield, History, Activity } from 'lucide-react';

interface Props {
  data: RegimeData;
}

export const RegimeView: React.FC<Props> = ({ data }) => {
  return (
    <div className="space-y-6">
      {/* Large Gauge & Active State Header */}
      <div className="panel-card p-6 bg-gradient-to-r from-[#141414] via-[#1b1b1b] to-[#141414]">
        <div className="flex flex-col md:flex-row items-center justify-between gap-6">
          <div className="space-y-2">
            <div className="text-xs font-semibold text-amber-400 tracking-wider uppercase mono">
              Primary Macro Regime State
            </div>
            <div className="text-3xl font-extrabold text-white mono">{data.economic_regime}</div>
            <p className="text-xs text-[#8b949e] max-w-xl">{data.forecast_summary}</p>
          </div>

          <div className="flex items-center gap-6">
            <div className="text-center p-3 bg-[#0a0a0a] border border-[#2c2c2c] rounded-lg">
              <div className="text-[10px] text-[#8b949e] uppercase font-bold mono">Transition Risk</div>
              <div className="text-2xl font-bold text-red-400 mono">{data.transition_probability}%</div>
            </div>

            <div className="text-center p-3 bg-[#0a0a0a] border border-[#2c2c2c] rounded-lg">
              <div className="text-[10px] text-[#8b949e] uppercase font-bold mono">Historical Match</div>
              <div className="text-sm font-bold text-emerald-400 mono mt-1">{data.historical_match}</div>
            </div>
          </div>
        </div>
      </div>

      {/* Grid Matrix of Sub-regimes */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Inflation Regime</div>
          <div className="text-base font-bold text-amber-400 mono">{data.inflation_regime}</div>
        </div>

        <div className="panel-card p-[#10px] p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Liquidity State</div>
          <div className="text-base font-bold text-blue-400 mono">{data.liquidity_state}</div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Monetary Policy</div>
          <div className="text-base font-bold text-emerald-400 mono">{data.monetary_policy}</div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Risk Appetite</div>
          <div className="text-base font-bold text-purple-400 mono">{data.risk_appetite}</div>
        </div>
      </div>
    </div>
  );
};
