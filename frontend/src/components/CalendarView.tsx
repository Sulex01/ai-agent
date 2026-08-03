import React from 'react';
import { CalendarData } from '../types';
import { Calendar as CalIcon, Clock, AlertTriangle } from 'lucide-react';

interface Props {
  data: CalendarData;
}

export const CalendarView: React.FC<Props> = ({ data }) => {
  const events = [
    { title: 'US Core CPI YoY', time: 'Tomorrow 13:30 UTC', importance: '98/100', vol: 'HIGH', narrative: 'Inflation Cooling' },
    { title: 'Non-Farm Payrolls', time: 'Friday 13:30 UTC', importance: '94/100', vol: 'HIGH', narrative: 'Labor Market Tightness' },
    { title: 'FOMC Rate Decision', time: 'Next Wed 18:00 UTC', importance: '100/100', vol: 'EXTREME', narrative: 'Terminal Rate Guidance' },
  ];

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Upcoming Releases</div>
          <div className="text-2xl font-bold text-white mono">{data.upcoming_events_count} Events</div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Critical Tier-1 Releases</div>
          <div className="text-2xl font-bold text-red-400 mono">{data.critical_events_count} Critical</div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Volatility Environment</div>
          <div className="text-sm font-bold text-amber-400 mono">{data.week_volatility_type}</div>
        </div>
      </div>

      <div className="panel-card p-5">
        <div className="flex items-center gap-2 text-sm font-semibold text-white mb-4">
          <CalIcon className="w-4 h-4 text-emerald-400" />
          <span>Upcoming Economic Release Schedule</span>
        </div>

        <div className="space-y-3">
          {events.map((ev, idx) => (
            <div key={idx} className="p-4 bg-[#141414] border border-[#2c2c2c] rounded-md flex flex-col md:flex-row items-start md:items-center justify-between gap-3">
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-bold text-white">{ev.title}</span>
                  <span className="text-[10px] bg-red-950/50 text-red-400 border border-red-800/40 px-2 py-0.5 rounded mono">
                    {ev.importance}
                  </span>
                </div>
                <div className="text-xs text-[#8b949e] mt-1">Narrative: {ev.narrative}</div>
              </div>

              <div className="flex items-center gap-4 text-xs font-mono">
                <div className="flex items-center gap-1.5 text-emerald-400">
                  <Clock className="w-3.5 h-3.5" />
                  <span>{ev.time}</span>
                </div>

                <div className="text-amber-400 bg-amber-950/30 px-2 py-1 rounded border border-amber-800/30">
                  Vol: {ev.vol}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
