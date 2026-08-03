import React from 'react';
import { ExpectationsData } from '../types';
import { TrendingUp, Target, BarChart2, Flame } from 'lucide-react';

interface Props {
  data: ExpectationsData;
}

export const ExpectationsView: React.FC<Props> = ({ data }) => {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Surprise Score</div>
          <div className="text-2xl font-bold text-amber-400 mono">{data.surprise_score}/100</div>
          <div className="text-[11px] text-[#8b949e] mt-1">Positive Macro Divergence</div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Pricing State</div>
          <div className="text-base font-bold text-emerald-400 mono">{data.pricing_state}</div>
          <div className="text-[11px] text-[#8b949e] mt-1">Rates & Swaps Aligned</div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Mispricing Score</div>
          <div className="text-2xl font-bold text-blue-400 mono">{data.mispricing_score}/100</div>
          <div className="text-[11px] text-[#8b949e] mt-1">Low Arbitrage Gap</div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Positioning Bias</div>
          <div className="text-base font-bold text-purple-400 mono">{data.positioning_bias}</div>
          <div className="text-[11px] text-[#8b949e] mt-1">Institutional Flow Direction</div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="panel-card p-5 space-y-4">
          <div className="flex items-center gap-2 text-sm font-semibold text-white">
            <Target className="w-4 h-4 text-emerald-400" />
            <span>Consensus & Alignment Breakdown</span>
          </div>

          <div className="p-3 bg-[#141414] border border-[#2c2c2c] rounded-md text-xs text-[#f0f6fc]">
            <strong>Consensus Summary:</strong> {data.consensus_summary}
          </div>

          <div className="p-3 bg-[#141414] border border-[#2c2c2c] rounded-md text-xs text-[#8b949e]">
            <strong className="text-white">Alignment Summary:</strong> {data.alignment_summary}
          </div>
        </div>

        <div className="panel-card p-5 space-y-4">
          <div className="flex items-center gap-2 text-sm font-semibold text-white">
            <Flame className="w-4 h-4 text-amber-400" />
            <span>Surprise Score Heatmap</span>
          </div>

          <div className="grid grid-cols-2 gap-3">
            {Object.entries(data.heatmap_data).map(([key, val]) => (
              <div key={key} className="p-3 bg-[#141414] border border-[#2c2c2c] rounded-md flex items-center justify-between">
                <span className="text-xs text-[#8b949e] font-medium">{key}</span>
                <span className="text-sm font-bold text-amber-400 mono">{val}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
