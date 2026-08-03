import React from 'react';
import { LayoutDashboard, Globe2, TrendingUp, Sliders, Layers, Zap, Calendar, PieChart, ShieldCheck, BookOpen } from 'lucide-react';
import type { NavView } from '../types';

interface SidebarProps {
  currentView: NavView;
  onSelectView: (view: NavView) => void;
}

const items: { id: NavView; label: string; icon: React.ReactNode; badge?: string }[] = [
  { id: 'executive',   label: 'Executive Dashboard',    icon: <LayoutDashboard size={15} /> },
  { id: 'macro',       label: 'Macro Intelligence',     icon: <Globe2 size={15} />,          badge: '11 Depts' },
  { id: 'expectations',label: 'Market Expectations',    icon: <TrendingUp size={15} /> },
  { id: 'regime',      label: 'Market Regime',          icon: <Sliders size={15} /> },
  { id: 'cross_asset', label: 'Cross Asset',            icon: <Layers size={15} /> },
  { id: 'decision',    label: 'Decision Engine',        icon: <Zap size={15} />,             badge: 'Institutional' },
  { id: 'calendar',    label: 'Economic Calendar',      icon: <Calendar size={15} /> },
  { id: 'portfolio',   label: 'Portfolio Command',      icon: <PieChart size={15} /> },
  { id: 'validation',  label: 'Validation Framework',   icon: <ShieldCheck size={15} /> },
  { id: 'research',    label: 'Research Workspace',     icon: <BookOpen size={15} /> },
];

export const Sidebar: React.FC<SidebarProps> = ({ currentView, onSelectView }) => (
  <aside className="sidebar">
    <div className="sidebar-section">
      <div className="sidebar-section-label">Dashboards</div>
      <nav className="sidebar-nav">
        {items.map((item) => (
          <button
            key={item.id}
            className={`sidebar-item ${currentView === item.id ? 'active' : ''}`}
            onClick={() => onSelectView(item.id)}
          >
            <span className="sidebar-item-left">
              {item.icon}
              <span>{item.label}</span>
            </span>
            {item.badge && <span className="sidebar-badge">{item.badge}</span>}
          </button>
        ))}
      </nav>
    </div>

    <div className="sidebar-footer">
      <div className="sidebar-footer-card">
        <div className="sidebar-footer-title">FIOS Engine v21</div>
        <div className="sidebar-footer-sub">Intelligence Layer Active</div>
      </div>
    </div>
  </aside>
);
