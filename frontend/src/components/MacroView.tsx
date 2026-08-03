import React from 'react';
import { MacroData } from '../types';
import { Globe, TrendingUp, AlertTriangle, CheckCircle } from 'lucide-react';

interface Props {
  data: MacroData;
}

export const MacroView: React.FC<Props> = ({ data }) => {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between panel-card p-4">
        <div>
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <Globe className="w-5 h-5 text-emerald-400" />
            Macro Intelligence Department Scorecard
          </h2>
          <p className="text-xs text-[#8b949e] mt-0.5">
            Synchronized analysis across 11 primary economic departments
          </p>
        </div>
        <div className="text-right">
          <div className="text-xs text-[#8b949e]">Aggregate Macro Composite</div>
          <div className="text-xl font-bold text-emerald-400 mono">{data.overall_macro_score}/100</div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {data.departments.map((dept, idx) => (
          <div key={idx} className="panel-card p-4 flex flex-col justify-between space-y-3">
            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-bold text-white">{dept.department_name}</span>
                <span
                  className={`text-[10px] font-semibold px-2 py-0.5 rounded mono ${
                    dept.bias.includes('BEARISH') || dept.bias.includes('HAWKISH')
                      ? 'bg-amber-950/40 text-amber-400 border border-amber-800/40'
                      : 'bg-emerald-950/40 text-emerald-400 border border-emerald-800/40'
                  }`}
                >
                  {dept.bias}
                </span>
              </div>

              <div className="text-xs font-semibold text-[#f0f6fc] mb-1">{dept.current_state}</div>

              <div className="flex items-center justify-between text-[11px] text-[#8b949e] py-1 border-y border-[#2c2c2c] my-2">
                <span>Trend: <strong className="text-white mono">{dept.trend}</strong></span>
                <span>Confidence: <strong className="text-blue-400 mono">{dept.confidence}%</strong></span>
              </div>

              <div className="text-[11px] text-red-300 flex items-center gap-1.5 mt-2">
                <AlertTriangle className="w-3.5 h-3.5 text-red-400 shrink-0" />
                <span>{dept.risk}</span>
              </div>
            </div>

            <div className="bg-[#141414] p-2 rounded border border-[#2c2c2c] text-[10px] text-[#8b949e] space-y-1">
              {dept.evidence.map((ev, eIdx) => (
                <div key={eIdx} className="flex items-center gap-1">
                  <CheckCircle className="w-3 h-3 text-emerald-400 shrink-0" />
                  <span>{ev}</span>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
