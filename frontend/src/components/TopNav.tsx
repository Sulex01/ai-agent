import React, { useState, useEffect } from 'react';
import { Activity, ShieldCheck, Terminal, Search, Clock, Cpu } from 'lucide-react';

interface TopNavProps {
  currentRegime: string;
  isConnected: boolean;
}

export const TopNav: React.FC<TopNavProps> = ({ currentRegime, isConnected }) => {
  const [time, setTime] = useState<string>('');

  useEffect(() => {
    const update = () => {
      const now = new Date();
      setTime(now.toISOString().replace('T', ' ').substring(0, 19) + ' UTC');
    };
    update();
    const interval = setInterval(update, 1000);
    return () => clearInterval(interval);
  }, []);

  return (
    <header className="h-14 border-b border-[#2c2c2c] bg-[#141414] px-4 flex items-center justify-between select-none">
      {/* Left Branding */}
      <div className="flex items-center gap-3">
        <div className="w-8 h-8 rounded bg-gradient-to-br from-emerald-500 to-blue-600 flex items-center justify-center text-white font-bold text-sm shadow-md">
          FIOS
        </div>
        <div>
          <div className="flex items-center gap-2">
            <span className="font-bold tracking-wider text-sm mono text-white">MISSION CONTROL</span>
            <span className="text-[10px] bg-[#2c2c2c] text-emerald-400 px-1.5 py-0.5 rounded mono font-semibold">
              v21.0 INST
            </span>
          </div>
          <p className="text-[11px] text-[#8b949e]">Institutional Operating System</p>
        </div>
      </div>

      {/* Middle Active Status & Quick Search */}
      <div className="flex items-center gap-4">
        <div className="hidden md:flex items-center gap-2 bg-[#0a0a0a] border border-[#2c2c2c] px-3 py-1 rounded-md text-xs">
          <Search className="w-3.5 h-3.5 text-[#8b949e]" />
          <input
            type="text"
            placeholder="Command / Search (e.g. GET /macro, CPI, FOMC)..."
            className="bg-transparent text-xs text-white focus:outline-none w-64 mono"
          />
          <kbd className="text-[10px] bg-[#1b1b1b] border border-[#2c2c2c] text-[#8b949e] px-1 rounded">⌘K</kbd>
        </div>

        <div className="flex items-center gap-2 bg-[#1b1b1b] border border-[#2c2c2c] px-3 py-1 rounded-md text-xs">
          <Cpu className="w-3.5 h-3.5 text-amber-400" />
          <span className="text-[#8b949e]">Regime:</span>
          <span className="font-semibold text-amber-400 mono">{currentRegime}</span>
        </div>
      </div>

      {/* Right Telemetry */}
      <div className="flex items-center gap-4 text-xs">
        <div className="hidden lg:flex items-center gap-1.5 text-[#8b949e] mono">
          <Clock className="w-3.5 h-3.5 text-emerald-400" />
          <span>{time}</span>
        </div>

        <div className="flex items-center gap-2">
          <div
            className={`flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-medium border ${
              isConnected
                ? 'bg-emerald-950/50 text-emerald-400 border-emerald-800/50'
                : 'bg-blue-950/50 text-blue-400 border-blue-800/50'
            }`}
          >
            <span
              className={`w-2 h-2 rounded-full ${
                isConnected ? 'bg-emerald-400 animate-pulse' : 'bg-blue-400'
              }`}
            />
            <span>{isConnected ? 'LIVE WS CONNECTED' : 'LOCAL ENGINE MODE'}</span>
          </div>
        </div>
      </div>
    </header>
  );
};
