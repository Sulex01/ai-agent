import React from 'react';
import { ResearchData } from '../types';
import { BookOpen, FileText, Download, Sparkles } from 'lucide-react';

interface Props {
  data: ResearchData;
}

export const ResearchView: React.FC<Props> = ({ data }) => {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between panel-card p-4">
        <div>
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <BookOpen className="w-5 h-5 text-purple-400" />
            Institutional Research Workspace
          </h2>
          <p className="text-xs text-[#8b949e] mt-0.5">
            Automated intelligence reports generated deterministically across all FIOS engines
          </p>
        </div>

        <button className="flex items-center gap-1.5 bg-purple-600 hover:bg-purple-500 text-white px-3 py-1.5 rounded text-xs font-semibold shadow-md transition">
          <Download className="w-3.5 h-3.5" />
          <span>Export All PDF</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="panel-card p-5 space-y-3">
          <div className="flex items-center gap-2 text-xs font-bold text-emerald-400 uppercase tracking-wider mono">
            <Sparkles className="w-3.5 h-3.5" />
            <span>Morning Brief</span>
          </div>
          <p className="text-xs text-white leading-relaxed">{data.morning_brief}</p>
        </div>

        <div className="panel-card p-5 space-y-3">
          <div className="flex items-center gap-2 text-xs font-bold text-blue-400 uppercase tracking-wider mono">
            <Sparkles className="w-3.5 h-3.5" />
            <span>Executive Brief</span>
          </div>
          <p className="text-xs text-white leading-relaxed">{data.executive_brief}</p>
        </div>

        <div className="panel-card p-5 space-y-3">
          <div className="flex items-center gap-2 text-xs font-bold text-amber-400 uppercase tracking-wider mono">
            <Sparkles className="w-3.5 h-3.5" />
            <span>Weekly Outlook</span>
          </div>
          <p className="text-xs text-white leading-relaxed">{data.weekly_outlook}</p>
        </div>

        <div className="panel-card p-5 space-y-3">
          <div className="flex items-center gap-2 text-xs font-bold text-purple-400 uppercase tracking-wider mono">
            <Sparkles className="w-3.5 h-3.5" />
            <span>Monthly Macro Outlook</span>
          </div>
          <p className="text-xs text-white leading-relaxed">{data.monthly_outlook}</p>
        </div>
      </div>

      <div className="panel-card p-5 space-y-3">
        <div className="text-xs font-semibold text-[#8b949e] uppercase tracking-wider mono">
          Available Intelligence Artifacts
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {data.available_reports.map((rep, idx) => (
            <div key={idx} className="p-3 bg-[#141414] border border-[#2c2c2c] rounded-md flex items-center justify-between">
              <div className="flex items-center gap-2 overflow-hidden">
                <FileText className="w-4 h-4 text-purple-400 shrink-0" />
                <span className="text-xs text-white truncate font-medium">{rep}</span>
              </div>
              <Download className="w-3.5 h-3.5 text-[#8b949e] hover:text-white cursor-pointer" />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
