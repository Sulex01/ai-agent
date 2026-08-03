import React from 'react';
import type { CalendarData } from '../types';
import { Calendar as CalIcon, Clock } from 'lucide-react';

const events = [
  { title: 'US Core CPI YoY', time: 'Tomorrow 13:30 UTC', importance: '98/100', vol: 'HIGH', narrative: 'Inflation Cooling' },
  { title: 'Non-Farm Payrolls', time: 'Friday 13:30 UTC', importance: '94/100', vol: 'HIGH', narrative: 'Labor Market Tightness' },
  { title: 'FOMC Rate Decision', time: 'Next Wed 18:00 UTC', importance: '100/100', vol: 'EXTREME', narrative: 'Terminal Rate Guidance' },
];

export const CalendarView: React.FC<{ data: CalendarData }> = ({ data }) => (
  <div className="view-stack">
    <div className="grid-3">
      <div className="card">
        <div className="card-label">Upcoming Releases</div>
        <div className="card-value-large white">{data.upcoming_events_count} <span style={{ fontSize: 14 }}>Events</span></div>
      </div>
      <div className="card">
        <div className="card-label">Critical Tier-1</div>
        <div className="card-value-large red">{data.critical_events_count} <span style={{ fontSize: 14 }}>Critical</span></div>
      </div>
      <div className="card">
        <div className="card-label">Volatility Environment</div>
        <div className="card-value-med amber">{data.week_volatility_type}</div>
      </div>
    </div>

    <div className="card">
      <div className="section-title" style={{ marginBottom: 14 }}><CalIcon size={15} color="var(--accent-emerald)" /> Upcoming Economic Release Schedule</div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
        {events.map((ev, i) => (
          <div key={i} className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, padding: 16, background: 'var(--bg-panel)' }}>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                <span className="white" style={{ fontSize: 13, fontWeight: 700 }}>{ev.title}</span>
                <span className="tag tag-red">{ev.importance}</span>
              </div>
              <div className="muted" style={{ fontSize: 11 }}>Narrative: {ev.narrative}</div>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
              <div className="emerald mono" style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 12 }}>
                <Clock size={13} />
                {ev.time}
              </div>
              <span className="tag tag-amber">Vol: {ev.vol}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  </div>
);
