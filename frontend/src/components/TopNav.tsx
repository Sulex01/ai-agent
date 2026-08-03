import React, { useState, useEffect } from 'react';
import { Activity } from 'lucide-react';

interface TopNavProps {
  currentRegime: string;
  isConnected: boolean;
}

export const TopNav: React.FC<TopNavProps> = ({ currentRegime, isConnected }) => {
  const [time, setTime] = useState('');

  useEffect(() => {
    const update = () => {
      const now = new Date();
      setTime(now.toISOString().replace('T', ' ').slice(0, 19) + ' UTC');
    };
    update();
    const interval = setInterval(update, 1000);
    return () => clearInterval(interval);
  }, []);

  return (
    <header className="topnav">
      <div className="topnav-brand">
        <div className="topnav-logo">FIOS</div>
        <div>
          <div className="topnav-title">Mission Control</div>
          <div className="topnav-subtitle">Institutional Operating System — Sprint 21</div>
        </div>
      </div>

      <div className="topnav-center">
        <div className="topnav-regime-badge">
          <Activity size={13} color="var(--accent-amber)" />
          <span className="topnav-regime-label">Active Regime:</span>
          <span className="topnav-regime-value">{currentRegime}</span>
        </div>
      </div>

      <div className="topnav-right">
        <span className="topnav-time">{time}</span>
        <div className={`live-badge ${isConnected ? 'connected' : 'local'}`}>
          <span className={`live-dot ${isConnected ? 'pulse' : ''}`} />
          {isConnected ? 'LIVE BACKEND' : 'LOCAL DATA'}
        </div>
      </div>
    </header>
  );
};
