import React from 'react';
import { Clock, ShieldAlert, PieChart, BookOpen } from 'lucide-react';
import type { NavView } from '../types';

interface BottomNavProps {
  currentView: NavView;
  onSelectView: (view: NavView) => void;
}

export const BottomNav: React.FC<BottomNavProps> = ({ currentView, onSelectView }) => {
  const tabs: { id: NavView; label: string; icon: React.ReactNode; badge?: string }[] = [
    { id: 'calendar', label: 'Timeline / Calendar', icon: <Clock size={14} />, badge: '14 Events' },
    { id: 'executive', label: 'Alerts & Risks', icon: <ShieldAlert size={14} />, badge: '3 Critical' },
    { id: 'portfolio', label: 'Portfolio Command', icon: <PieChart size={14} /> },
    { id: 'research', label: 'Research Workspace', icon: <BookOpen size={14} /> },
  ];

  return (
    <div
      style={{
        height: 42,
        background: 'var(--bg-panel)',
        borderTop: '1px solid var(--border-color)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '0 16px',
        flexShrink: 0,
      }}
    >
      <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 6 }}>
        <span className="muted mono" style={{ fontSize: 10, fontWeight: 700, letterSpacing: 1, textTransform: 'uppercase', marginRight: 8 }}>
          BOTTOM COMMAND BAR
        </span>
        {tabs.map((t) => {
          const isActive = currentView === t.id;
          return (
            <button
              key={t.id}
              onClick={() => onSelectView(t.id)}
              className={`tag ${isActive ? 'tag-emerald' : 'tag-muted'}`}
              style={{
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: 6,
                padding: '4px 10px',
                fontSize: 11,
              }}
            >
              {t.icon}
              <span>{t.label}</span>
              {t.badge && (
                <span
                  style={{
                    fontSize: 9,
                    background: 'rgba(0,0,0,0.3)',
                    padding: '1px 5px',
                    borderRadius: 3,
                    fontFamily: 'JetBrains Mono',
                  }}
                >
                  {t.badge}
                </span>
              )}
            </button>
          );
        })}
      </div>

      <div className="muted mono" style={{ fontSize: 10 }}>
        FIOS INSTITUTIONAL OPERATING SYSTEM • SPRINT 21
      </div>
    </div>
  );
};
