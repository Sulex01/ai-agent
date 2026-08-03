import React from 'react';
import type { ResearchData } from '../types';
import { BookOpen, FileText, Download, Sparkles } from 'lucide-react';

export const ResearchView: React.FC<{ data: ResearchData }> = ({ data }) => (
  <div className="view-stack">
    <div className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
      <div>
        <div className="section-title"><BookOpen size={16} color="var(--accent-purple)" /> Institutional Research Workspace</div>
        <div className="muted" style={{ fontSize: 11, marginTop: 4 }}>Automated intelligence reports generated deterministically across all FIOS engines</div>
      </div>
      <button className="tag tag-blue" style={{ cursor: 'pointer', padding: '6px 12px', fontSize: 11 }}>
        <Download size={13} style={{ marginRight: 6 }} /> Export All PDF
      </button>
    </div>

    <div className="grid-2">
      <div className="card view-stack" style={{ gap: 10 }}>
        <div className="section-title emerald mono" style={{ fontSize: 11 }}><Sparkles size={13} /> Morning Brief</div>
        <p className="white" style={{ fontSize: 12, lineHeight: 1.6 }}>{data.morning_brief}</p>
      </div>

      <div className="card view-stack" style={{ gap: 10 }}>
        <div className="section-title blue mono" style={{ fontSize: 11 }}><Sparkles size={13} /> Executive Brief</div>
        <p className="white" style={{ fontSize: 12, lineHeight: 1.6 }}>{data.executive_brief}</p>
      </div>

      <div className="card view-stack" style={{ gap: 10 }}>
        <div className="section-title amber mono" style={{ fontSize: 11 }}><Sparkles size={13} /> Weekly Outlook</div>
        <p className="white" style={{ fontSize: 12, lineHeight: 1.6 }}>{data.weekly_outlook}</p>
      </div>

      <div className="card view-stack" style={{ gap: 10 }}>
        <div className="section-title purple mono" style={{ fontSize: 11 }}><Sparkles size={13} /> Monthly Macro Outlook</div>
        <p className="white" style={{ fontSize: 12, lineHeight: 1.6 }}>{data.monthly_outlook}</p>
      </div>
    </div>

    <div className="card view-stack" style={{ gap: 12 }}>
      <div className="card-label">Available Intelligence Artifacts</div>
      <div className="grid-4" style={{ gap: 10 }}>
        {data.available_reports.map((rep, i) => (
          <div key={i} className="card" style={{ padding: 12, display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'var(--bg-panel)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, overflow: 'hidden' }}>
              <FileText size={14} color="var(--accent-purple)" style={{ flexShrink: 0 }} />
              <span className="white" style={{ fontSize: 11, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{rep}</span>
            </div>
            <Download size={13} className="muted" style={{ cursor: 'pointer', flexShrink: 0 }} />
          </div>
        ))}
      </div>
    </div>
  </div>
);
