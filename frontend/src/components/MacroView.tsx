import React from 'react';
import type { MacroData } from '../types';
import { Globe, AlertTriangle, CheckCircle } from 'lucide-react';

export const MacroView: React.FC<{ data: MacroData }> = ({ data }) => (
  <div className="view-stack">
    <div className="card" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
      <div>
        <div className="section-title"><Globe size={16} color="var(--accent-emerald)" /> Macro Intelligence — 11 Department Scorecard</div>
        <div style={{ fontSize: 11, color: 'var(--text-muted)', marginTop: 4 }}>Synchronized economic analysis across all primary departments</div>
      </div>
      <div style={{ textAlign: 'right' }}>
        <div className="card-label">Macro Composite</div>
        <div className="card-value-large emerald">{data.overall_macro_score}<span style={{ fontSize: 14 }}>/100</span></div>
      </div>
    </div>

    <div className="grid-3">
      {data.departments.map((dept, i) => {
        const isHawkish = dept.bias.includes('BEARISH') || dept.bias.includes('HAWKISH');
        return (
          <div key={i} className="card view-stack" style={{ gap: 12 }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <span style={{ fontWeight: 700, fontSize: 14, color: 'var(--text-main)' }}>{dept.department_name}</span>
              <span className={`tag ${isHawkish ? 'tag-amber' : 'tag-emerald'}`}>{dept.bias}</span>
            </div>

            <div style={{ fontSize: 12, fontWeight: 600, color: 'var(--text-main)' }}>{dept.current_state}</div>

            <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 11, padding: '6px 0', borderTop: '1px solid var(--border-color)', borderBottom: '1px solid var(--border-color)', color: 'var(--text-muted)' }}>
              <span>Trend: <strong className="white mono">{dept.trend}</strong></span>
              <span>Confidence: <strong className="blue mono">{dept.confidence}%</strong></span>
            </div>

            <div style={{ fontSize: 11, color: '#fca5a5', display: 'flex', alignItems: 'center', gap: 6 }}>
              <AlertTriangle size={12} color="var(--accent-red)" style={{ flexShrink: 0 }} />
              {dept.risk}
            </div>

            <div className="card" style={{ padding: '8px 10px', display: 'flex', flexDirection: 'column', gap: 4 }}>
              {dept.evidence.map((ev, ei) => (
                <div key={ei} style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 10, color: 'var(--text-muted)' }}>
                  <CheckCircle size={11} color="var(--accent-emerald)" style={{ flexShrink: 0 }} />
                  {ev}
                </div>
              ))}
            </div>
          </div>
        );
      })}
    </div>
  </div>
);
