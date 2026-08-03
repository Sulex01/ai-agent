import React from 'react';
import {
  LayoutDashboard,
  Globe2,
  TrendingUp,
  Sliders,
  Layers,
  Zap,
  Calendar,
  PieChart,
  ShieldCheck,
  BookOpen,
  ChevronRight,
} from 'lucide-react';
import { NavView } from '../types';

interface SidebarProps {
  currentView: NavView;
  onSelectView: (view: NavView) => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ currentView, onSelectView }) => {
  const menuItems: { id: NavView; label: string; icon: React.ReactNode; badge?: string }[] = [
    { id: 'executive', label: 'Executive Dashboard', icon: <LayoutDashboard className="w-4 h-4" /> },
    { id: 'macro', label: 'Macro Intelligence', icon: <Globe2 className="w-4 h-4" />, badge: '11 Depts' },
    { id: 'expectations', label: 'Market Expectations', icon: <TrendingUp className="w-4 h-4" /> },
    { id: 'regime', label: 'Market Regime', icon: <Sliders className="w-4 h-4" /> },
    { id: 'cross_asset', label: 'Cross Asset', icon: <Layers className="w-4 h-4" /> },
    { id: 'decision', label: 'Decision Engine', icon: <Zap className="w-4 h-4" />, badge: 'Institutional' },
    { id: 'calendar', label: 'Economic Calendar', icon: <Calendar className="w-4 h-4" /> },
    { id: 'portfolio', label: 'Portfolio Command', icon: <PieChart className="w-4 h-4" /> },
    { id: 'validation', label: 'Validation Framework', icon: <ShieldCheck className="w-4 h-4" /> },
    { id: 'research', label: 'Research Workspace', icon: <BookOpen className="w-4 h-4" /> },
  ];

  return (
    <aside className="w-60 border-r border-[#2c2c2c] bg-[#141414] flex flex-col justify-between select-none">
      <div className="p-3">
        <div className="text-[10px] font-bold text-[#8b949e] uppercase tracking-wider px-3 mb-2 mono">
          Dashboards
        </div>

        <nav className="space-y-1">
          {menuItems.map((item) => {
            const active = currentView === item.id;
            return (
              <button
                key={item.id}
                onClick={() => onSelectView(item.id)}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-md text-xs font-medium transition-all ${
                  active
                    ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/30'
                    : 'text-[#8b949e] hover:text-white hover:bg-[#1b1b1b]'
                }`}
              >
                <div className="flex items-center gap-2.5">
                  {item.icon}
                  <span>{item.label}</span>
                </div>
                {item.badge ? (
                  <span className="text-[9px] bg-[#2c2c2c] px-1.5 py-0.5 rounded text-[#8b949e] mono font-semibold">
                    {item.badge}
                  </span>
                ) : active ? (
                  <ChevronRight className="w-3.5 h-3.5 text-emerald-400" />
                ) : null}
              </button>
            );
          })}
        </nav>
      </div>

      <div className="p-3 border-t border-[#2c2c2c]">
        <div className="bg-[#0a0a0a] border border-[#2c2c2c] p-2.5 rounded-md">
          <div className="text-[11px] font-semibold text-white mb-1">Terminal Mode</div>
          <div className="text-[10px] text-[#8b949e]">Connected to FIOS Intelligence Engine v21</div>
        </div>
      </div>
    </aside>
  );
};
