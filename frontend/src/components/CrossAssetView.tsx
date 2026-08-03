import React from 'react';
import type { CrossAssetData } from '../types';
import { Layers } from 'lucide-react';
import { TransmissionMap } from './TransmissionMap';

const assets = [
  { name: 'USD Index (DXY)', bias: 'BULLISH', cls: 'Currencies', score: '+85' },
  { name: 'US 2Y Treasury (TU)', bias: 'BEARISH', cls: 'Rates', score: '-78' },
  { name: 'Gold (XAUUSD)', bias: 'BEARISH', cls: 'Commodities', score: '-62' },
  { name: 'WTI Crude Oil', bias: 'NEUTRAL', cls: 'Commodities', score: '+15' },
  { name: 'S&P 500 (SPX)', bias: 'BEARISH', cls: 'Equities', score: '-54' },
  { name: 'Energy Sector (XLE)', bias: 'BULLISH', cls: 'Equities', score: '+91' },
  { name: 'Utilities Sector (XLU)', bias: 'BULLISH', cls: 'Equities', score: '+72' },
  { name: 'Tech Sector (XLK)', bias: 'BEARISH', cls: 'Equities', score: '-68' },
];

export const CrossAssetView: React.FC<{ data: CrossAssetData }> = ({ data }) => (
  <div className="view-stack">
    {/* Global Market Transmission Map Graph */}
    <TransmissionMap />

    <div className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
      <div>
        <div className="section-title"><Layers size={16} color="var(--accent-blue)" /> Cross Asset Transmission & Signal Matrix</div>
        <div className="muted" style={{ fontSize: 11, marginTop: 4 }}>Inter-market propagation chains across FX, Rates, Commodities, and Equity Factors</div>
      </div>
      <div style={{ textAlign: 'right' }}>
        <div className="card-label">Cross Asset Composite</div>
        <div className="card-value-large blue">{data.cross_asset_score}<span style={{ fontSize: 14 }}>/100</span></div>
      </div>
    </div>

    <div className="grid-4">
      <div className="card">
        <div className="card-label">Currencies</div>
        <div className="card-value-sm emerald">{data.currencies_bias}</div>
      </div>
      <div className="card">
        <div className="card-label">Treasuries</div>
        <div className="card-value-sm amber">{data.treasuries_bias}</div>
      </div>
      <div className="card">
        <div className="card-label">Commodities</div>
        <div className="card-value-sm white">{data.commodities_bias}</div>
      </div>
      <div className="card">
        <div className="card-label">Equities</div>
        <div className="card-value-sm purple">{data.equities_bias}</div>
      </div>
    </div>

    <div className="card">
      <div className="section-title" style={{ marginBottom: 14 }}>Asset Class Signal Table</div>
      <table className="mc-table">
        <thead>
          <tr>
            <th>Asset Name</th>
            <th>Class</th>
            <th>Institutional Bias</th>
            <th style={{ textAlign: 'right' }}>Signal</th>
          </tr>
        </thead>
        <tbody>
          {assets.map((item, i) => (
            <tr key={i}>
              <td className="white" style={{ fontWeight: 500 }}>{item.name}</td>
              <td className="muted">{item.cls}</td>
              <td>
                <span className={`tag ${item.bias === 'BULLISH' ? 'tag-emerald' : item.bias === 'BEARISH' ? 'tag-red' : 'tag-muted'}`}>
                  {item.bias}
                </span>
              </td>
              <td style={{ textAlign: 'right' }} className="white mono">{item.score}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  </div>
);
