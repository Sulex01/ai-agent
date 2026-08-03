import React from 'react';
import { CrossAssetData } from '../types';
import { Layers, ArrowRightLeft, DollarSign, Activity } from 'lucide-react';

interface Props {
  data: CrossAssetData;
}

export const CrossAssetView: React.FC<Props> = ({ data }) => {
  const assets = [
    { name: 'USD Index (DXY)', bias: 'BULLISH', class: 'Currencies', score: '+85' },
    { name: 'US 2Y Treasury (TU)', bias: 'BEARISH', class: 'Rates', score: '-78' },
    { name: 'Gold (XAUUSD)', bias: 'BEARISH', class: 'Commodities', score: '-62' },
    { name: 'WTI Crude Oil', bias: 'NEUTRAL', class: 'Commodities', score: '+15' },
    { name: 'S&P 500 (SPX)', bias: 'BEARISH', class: 'Equities', score: '-54' },
    { name: 'Energy Sector (XLE)', bias: 'BULLISH', class: 'Equities', score: '+91' },
    { name: 'Utilities Sector (XLU)', bias: 'BULLISH', class: 'Equities', score: '+72' },
    { name: 'Tech Sector (XLK)', bias: 'BEARISH', class: 'Equities', score: '-68' },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between panel-card p-4">
        <div>
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <Layers className="w-5 h-5 text-blue-400" />
            Cross Asset Transmission & Signal Matrix
          </h2>
          <p className="text-xs text-[#8b949e] mt-0.5">
            Inter-market propagation chains across FX, Rates, Commodities, and Equity Factors
          </p>
        </div>
        <div className="text-right">
          <div className="text-xs text-[#8b949e]">Cross Asset Composite</div>
          <div className="text-xl font-bold text-blue-400 mono">{data.cross_asset_score}/100</div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Currencies</div>
          <div className="text-sm font-bold text-emerald-400 mono">{data.currencies_bias}</div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Treasuries</div>
          <div className="text-sm font-bold text-amber-400 mono">{data.treasuries_bias}</div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Commodities</div>
          <div className="text-sm font-bold text-[#f0f6fc] mono">{data.commodities_bias}</div>
        </div>

        <div className="panel-card p-4">
          <div className="text-xs text-[#8b949e] font-medium mb-1">Equities</div>
          <div className="text-sm font-bold text-purple-400 mono">{data.equities_bias}</div>
        </div>
      </div>

      <div className="panel-card p-5">
        <div className="text-sm font-semibold text-white mb-4">Asset Class Signal Table</div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-[#2c2c2c] text-[#8b949e] font-medium">
                <th className="pb-2">Asset Name</th>
                <th className="pb-2">Class</th>
                <th className="pb-2">Institutional Bias</th>
                <th className="pb-2 text-right">Propagated Signal</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#2c2c2c]">
              {assets.map((item, idx) => (
                <tr key={idx} className="hover:bg-[#141414]">
                  <td className="py-2.5 font-medium text-white">{item.name}</td>
                  <td className="py-2.5 text-[#8b949e]">{item.class}</td>
                  <td className="py-2.5">
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-bold mono ${
                        item.bias === 'BULLISH'
                          ? 'bg-emerald-950/40 text-emerald-400 border border-emerald-800/40'
                          : item.bias === 'BEARISH'
                          ? 'bg-red-950/40 text-red-400 border border-red-800/40'
                          : 'bg-[#2c2c2c] text-[#8b949e]'
                      }`}
                    >
                      {item.bias}
                    </span>
                  </td>
                  <td className="py-2.5 text-right font-bold mono text-white">{item.score}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
