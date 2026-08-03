import React from 'react';
import { ValidationData } from '../types';
import { ShieldCheck, Award, TrendingUp, DollarSign } from 'lucide-react';

interface Props {
  data: ValidationData;
}

export const ValidationView: React.FC<Props> = ({ data }) => {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-6 gap-3">
        <div className="panel-card p-3.5">
          <div className="text-[11px] text-[#8b949e] font-medium mb-1">Accuracy</div>
          <div className="text-xl font-bold text-emerald-400 mono">{data.accuracy_score}%</div>
        </div>

        <div className="panel-card p-3.5">
          <div className="text-[11px] text-[#8b949e] font-medium mb-1">Win Rate</div>
          <div className="text-xl font-bold text-blue-400 mono">{data.win_rate_pct}%</div>
        </div>

        <div className="panel-card p-3.5">
          <div className="text-[11px] text-[#8b949e] font-medium mb-1">Sharpe Ratio</div>
          <div className="text-xl font-bold text-purple-400 mono">{data.sharpe_ratio}</div>
        </div>

        <div className="panel-card p-3.5">
          <div className="text-[11px] text-[#8b949e] font-medium mb-1">Max Drawdown</div>
          <div className="text-xl font-bold text-red-400 mono">-{data.max_drawdown_pct}%</div>
        </div>

        <div className="panel-card p-3.5">
          <div className="text-[11px] text-[#8b949e] font-medium mb-1">Calibration</div>
          <div className="text-xl font-bold text-amber-400 mono">{data.calibration_score}%</div>
        </div>

        <div className="panel-card p-3.5">
          <div className="text-[11px] text-[#8b949e] font-medium mb-1">Quality Grade</div>
          <div className="text-xl font-bold text-emerald-400 mono">A+</div>
        </div>
      </div>

      <div className="panel-card p-5 space-y-4">
        <div className="flex items-center gap-2 text-sm font-semibold text-white">
          <Award className="w-4 h-4 text-emerald-400" />
          <span>Institutional Backtest & Shadow Portfolio Performance</span>
        </div>

        <div className="p-4 bg-[#141414] border border-[#2c2c2c] rounded-md flex items-center justify-between">
          <div>
            <div className="text-xs text-[#8b949e]">Simulated Outperformance PnL</div>
            <div className="text-2xl font-bold text-emerald-400 mono">
              +${data.pnl_simulated.toLocaleString()} USD
            </div>
          </div>

          <div className="text-right">
            <div className="text-xs text-[#8b949e]">Shadow Portfolio Status</div>
            <div className="text-xs font-bold text-white mono mt-1">{data.shadow_portfolio_status}</div>
          </div>
        </div>
      </div>
    </div>
  );
};
