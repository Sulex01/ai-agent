import React, { useState } from 'react';
import { Cpu } from 'lucide-react';

interface Node {
  id: string;
  name: string;
  category: 'Macro' | 'Policy' | 'FX' | 'Rates' | 'Commodities' | 'Equities';
  status: string;
  signal: 'BULLISH' | 'BEARISH' | 'NEUTRAL';
  x: number;
  y: number;
}

const nodes: Node[] = [
  // Row 0
  { id: 'CPI', name: 'CPI Inflation', category: 'Macro', status: '+3.4% YoY Sticky', signal: 'BEARISH', x: 50, y: 50 },
  { id: 'Fed', name: 'Fed Monetary Policy', category: 'Policy', status: 'Hawkish Hold', signal: 'BEARISH', x: 300, y: 50 },
  { id: 'USD', name: 'USD Index (DXY)', category: 'FX', status: 'Strong Momentum', signal: 'BULLISH', x: 550, y: 50 },

  // Row 1
  { id: 'PMI', name: 'Manufacturing PMI', category: 'Macro', status: '50.8 Expanding', signal: 'BULLISH', x: 50, y: 160 },
  { id: 'Rates', name: '2Y Treasury Yield', category: 'Rates', status: '4.82% Upward', signal: 'BEARISH', x: 300, y: 160 },
  { id: 'Gold', name: 'Gold (XAUUSD)', category: 'Commodities', status: 'Under Pressure', signal: 'BEARISH', x: 450, y: 160 },
  { id: 'SP500', name: 'S&P 500 (SPX)', category: 'Equities', status: 'Defensive Drag', signal: 'BEARISH', x: 600, y: 160 },

  // Row 2
  { id: 'Housing', name: 'Housing Market', category: 'Macro', status: 'Cooling Activity', signal: 'BEARISH', x: 50, y: 270 },
  { id: 'Liquidity', name: 'Market Liquidity', category: 'Rates', status: 'QT Tightening', signal: 'BEARISH', x: 250, y: 270 },
  { id: 'Oil', name: 'Crude Oil (WTI)', category: 'Commodities', status: '$82.50 Balanced', signal: 'NEUTRAL', x: 450, y: 270 },
  { id: 'Tech', name: 'Tech Sector (XLK)', category: 'Equities', status: 'High Beta Weakness', signal: 'BEARISH', x: 600, y: 270 },
];

const connections = [
  // Horizontal connections
  { from: 'CPI', to: 'Fed', label: 'Rate Hike Impulse', active: true },
  { from: 'Fed', to: 'USD', label: 'Yield Advantage', active: true },
  { from: 'PMI', to: 'Rates', label: 'Growth Repricing', active: true },
  { from: 'Rates', to: 'Gold', label: 'Real Yield Pressure', active: true },
  { from: 'Gold', to: 'SP500', label: 'Risk Sentiment', active: true },
  { from: 'Housing', to: 'Liquidity', label: 'Credit Contraction', active: true },
  { from: 'Liquidity', to: 'Oil', label: 'Demand Channel', active: false },
  { from: 'Oil', to: 'Tech', label: 'Input Cost Pressure', active: true },

  // Vertical connections
  { from: 'CPI', to: 'PMI', label: 'Cost Transmission', active: true },
  { from: 'PMI', to: 'Housing', label: 'Economic Activity', active: false },
  { from: 'Fed', to: 'Rates', label: 'Policy Transmission', active: true },
  { from: 'Rates', to: 'Liquidity', label: 'Funding Rate', active: true },
  { from: 'USD', to: 'SP500', label: 'FX Headwind', active: true },
  { from: 'Gold', to: 'Oil', label: 'Commodity Basket', active: false },
  { from: 'SP500', to: 'Tech', label: 'Factor Beta', active: true },
];

export const TransmissionMap: React.FC = () => {
  const [selectedNode, setSelectedNode] = useState<Node | null>(nodes[0]);

  return (
    <div className="card view-stack" style={{ gap: 16 }}>
      <div className="section-header" style={{ marginBottom: 0 }}>
        <div>
          <div className="section-title">
            <Cpu size={16} color="var(--accent-emerald)" /> GLOBAL MARKET TRANSMISSION MAP
          </div>
          <div className="muted" style={{ fontSize: 11, marginTop: 2 }}>
            Real-time causal propagation network across macro indicators, central bank policy, rates, and multi-asset classes
          </div>
        </div>
        {selectedNode && (
          <span className="tag tag-emerald mono" style={{ fontSize: 11 }}>
            SELECTED: {selectedNode.name} ({selectedNode.signal})
          </span>
        )}
      </div>

      {/* SVG Interactive Map */}
      <div className="card" style={{ background: '#070707', padding: 20, position: 'relative', overflowX: 'auto' }}>
        <svg width="680" height="320" style={{ display: 'block', margin: '0 auto' }}>
          {/* Draw Connection Lines */}
          {connections.map((conn, idx) => {
            const start = nodes.find((n) => n.id === conn.from);
            const end = nodes.find((n) => n.id === conn.to);
            if (!start || !end) return null;

            return (
              <g key={idx}>
                <line
                  x1={start.x}
                  y1={start.y}
                  x2={end.x}
                  y2={end.y}
                  stroke={conn.active ? 'var(--accent-emerald)' : 'var(--border-color)'}
                  strokeWidth={conn.active ? 2 : 1}
                  strokeDasharray={conn.active ? '4 4' : 'none'}
                  style={{ opacity: conn.active ? 0.8 : 0.4 }}
                />
              </g>
            );
          })}

          {/* Draw Nodes */}
          {nodes.map((node) => {
            const isSelected = selectedNode?.id === node.id;
            const signalColor =
              node.signal === 'BULLISH'
                ? 'var(--accent-emerald)'
                : node.signal === 'BEARISH'
                ? 'var(--accent-red)'
                : 'var(--accent-amber)';

            return (
              <g
                key={node.id}
                transform={`translate(${node.x}, ${node.y})`}
                onClick={() => setSelectedNode(node)}
                style={{ cursor: 'pointer' }}
              >
                {/* Outer Circle */}
                <circle
                  r={isSelected ? 26 : 22}
                  fill="#141414"
                  stroke={isSelected ? 'var(--text-main)' : signalColor}
                  strokeWidth={isSelected ? 3 : 1.5}
                />

                {/* Pulse ring for key triggers */}
                {node.id === 'CPI' && (
                  <circle r={28} fill="none" stroke="var(--accent-emerald)" strokeWidth={1} style={{ opacity: 0.6 }} />
                )}

                {/* Node Label ID */}
                <text
                  textAnchor="middle"
                  dy="4"
                  fill="var(--text-main)"
                  fontSize={10}
                  fontWeight={700}
                  fontFamily="JetBrains Mono"
                >
                  {node.id}
                </text>

                {/* Status indicator pill */}
                <text
                  textAnchor="middle"
                  dy="38"
                  fill="var(--text-muted)"
                  fontSize={9}
                  fontFamily="Inter"
                >
                  {node.name.split(' ')[0]}
                </text>
              </g>
            );
          })}
        </svg>
      </div>

      {/* Selected Node Details Box */}
      {selectedNode && (
        <div className="card" style={{ background: 'var(--bg-panel)', padding: 14, display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
              <span className="white mono" style={{ fontWeight: 700, fontSize: 13 }}>{selectedNode.name}</span>
              <span className={`tag ${selectedNode.signal === 'BULLISH' ? 'tag-emerald' : selectedNode.signal === 'BEARISH' ? 'tag-red' : 'tag-amber'}`}>
                {selectedNode.signal}
              </span>
              <span className="tag tag-muted">{selectedNode.category}</span>
            </div>
            <div className="muted" style={{ fontSize: 11 }}>Current State: <strong className="white">{selectedNode.status}</strong></div>
          </div>

          <div style={{ display: 'flex', gap: 8 }}>
            <span className="tag tag-blue mono" style={{ fontSize: 10 }}>
              Transmissions: {connections.filter((c) => c.from === selectedNode.id || c.to === selectedNode.id).length} Active Channels
            </span>
          </div>
        </div>
      )}
    </div>
  );
};
